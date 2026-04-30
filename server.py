from flask import Flask, request, jsonify
from flask_cors import CORS
import nzpy
import numpy as np
from sentence_transformers import SentenceTransformer
import os
from typing import List, Dict, Tuple
import logging
import requests

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Load the embedding model globally
logger.info("Loading embedding model...")
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
logger.info("Embedding model loaded successfully")

def get_db_connection(config: Dict) -> nzpy.Connection:
    """Create a connection to Netezza database"""
    try:
        conn = nzpy.connect(
            host=config['host'],
            port=int(config['port']),
            user=config['username'],
            password=config['password'],
            database=config['database'],
            securityLevel=0
        )
        return conn
    except Exception as e:
        logger.error(f"Database connection error: {str(e)}")
        raise

def generate_embedding(text: str) -> List[float]:
    """Generate embedding for the given text using all-MiniLM-L6-v2"""
    try:
        embedding = embedding_model.encode(text)
        return embedding.tolist()
    except Exception as e:
        logger.error(f"Embedding generation error: {str(e)}")
        raise

def cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
    """Calculate cosine similarity between two vectors"""
    vec1 = np.array(vec1)
    vec2 = np.array(vec2)
    
    dot_product = np.dot(vec1, vec2)
    norm1 = np.linalg.norm(vec1)
    norm2 = np.linalg.norm(vec2)
    
    if norm1 == 0 or norm2 == 0:
        return 0.0
    
    return float(dot_product / (norm1 * norm2))

def search_similar_vectors(conn: nzpy.Connection, config: Dict, query_embedding: List[float], top_k: int = 5) -> List[Dict]:
    """Search for similar vectors in the database using Netezza's cosine distance operator"""
    try:
        cursor = conn.cursor()
        
        # Convert query embedding to string format for Netezza
        embedding_str = '[' + ','.join(map(str, query_embedding)) + ']'
        
        # Use Netezza's native cosine distance operator <=> for efficient similarity search
        # The <=> operator returns cosine distance (0 = identical, 2 = opposite)
        # We convert to similarity: similarity = 1 - (distance / 2)
        # Specify vector dimensions (384 for all-MiniLM-L6-v2)
        # Cast embeddings column to vector type for comparison
        query = f"""
            SET DATATYPE_BACKWARD_COMPATIBILITY ON; SELECT
                idx,
                file_name,
                plain_text,
                embeddings,
                1 - (embeddings::vector(384) <=> '{embedding_str}'::vector(384)) as similarity
            FROM {config['schema']}.{config['tablename']}
            WHERE embeddings IS NOT NULL
            ORDER BY embeddings::vector(384) <=> '{embedding_str}'::vector(384)
            LIMIT {top_k}
        """
        
        cursor.execute(query)
        results = cursor.fetchall()
        
        # Format results
        top_results = []
        for row in results:
            record_idx, file_name, plain_text, embeddings, similarity = row
            top_results.append({
                'idx': record_idx,
                'filename': file_name,
                'text': plain_text,
                'similarity': float(similarity) if similarity is not None else 0.0
            })
        
        cursor.close()
        return top_results
        
    except Exception as e:
        logger.error(f"Vector search error: {str(e)}")
        raise

def generate_answer_with_llm(question: str, context_docs: List[Dict]) -> str:
    """Generate answer using local Ollama LLM based on retrieved context"""
    try:
        # Check if we have any relevant context
        if not context_docs or context_docs[0]['similarity'] < 0.3:
            return "I couldn't find relevant information in the knowledge base to answer your question. Please try rephrasing or ask something else."
        
        # Build context from top 3 most relevant documents
        context = "\n\n".join([
            f"Document {i+1}:\n{doc['text'][:800]}"
            for i, doc in enumerate(context_docs[:3])
        ])
        
        # Create prompt for Ollama
        prompt = f"""You are a helpful assistant. Answer the question based ONLY on the provided context. Be concise and accurate.

Context:
{context}

Question: {question}

Answer:"""
        
        # Call local Ollama API
        ollama_url = os.getenv('OLLAMA_URL', 'http://localhost:11434')
        ollama_model = os.getenv('OLLAMA_MODEL', 'llama2')
        
        try:
            response = requests.post(
                f'{ollama_url}/api/generate',
                json={
                    'model': ollama_model,
                    'prompt': prompt,
                    'stream': False,
                    'options': {
                        'temperature': 0.7,
                        'num_predict': 500
                    }
                },
                timeout=60
            )
            
            if response.status_code == 200:
                return response.json()['response'].strip()
            else:
                logger.error(f"Ollama API error: {response.status_code}")
                return "I encountered an error generating the answer. Please ensure Ollama is running (ollama serve)."
                
        except requests.exceptions.ConnectionError:
            logger.error("Cannot connect to Ollama. Is it running?")
            return "Cannot connect to Ollama. Please ensure Ollama is installed and running (run 'ollama serve' in terminal)."
        except requests.exceptions.Timeout:
            logger.error("Ollama request timed out")
            return "The request took too long. Please try a simpler question or check if Ollama is responding."
        
    except Exception as e:
        logger.error(f"Answer generation error: {str(e)}")
        return "I encountered an error while generating the answer. Please try again."
        
    except Exception as e:
        logger.error(f"Answer generation error: {str(e)}")
        return "I encountered an error while generating the answer. Please try again."

@app.route('/query', methods=['POST'])
def query():
    """Handle query requests from the frontend"""
    try:
        data = request.json
        question = data.get('question')
        config = data.get('config')
        
        if not question or not config:
            return jsonify({'error': 'Missing question or configuration'}), 400
        
        logger.info(f"Processing question: {question}")
        
        # Validate configuration
        required_fields = ['host', 'port', 'username', 'password', 'database', 'schema', 'tablename']
        missing_fields = [field for field in required_fields if not config.get(field)]
        if missing_fields:
            return jsonify({
                'error': f'Missing required configuration fields: {", ".join(missing_fields)}'
            }), 400
        
        # Generate embedding for the question
        logger.info("Generating embedding for question...")
        query_embedding = generate_embedding(question)
        
        # Connect to database
        logger.info("Connecting to database...")
        try:
            conn = get_db_connection(config)
        except Exception as db_error:
            error_msg = str(db_error)
            if 'Connection refused' in error_msg:
                return jsonify({
                    'error': f'Cannot connect to Netezza database at {config["host"]}:{config["port"]}. Please verify:\n1. Database server is running\n2. Host and port are correct\n3. Network connectivity\n4. Firewall settings'
                }), 500
            elif 'authentication' in error_msg.lower() or 'password' in error_msg.lower():
                return jsonify({
                    'error': 'Authentication failed. Please check your username and password.'
                }), 500
            else:
                return jsonify({
                    'error': f'Database connection error: {error_msg}'
                }), 500
        
        # Search for similar vectors
        logger.info("Searching for similar vectors...")
        similar_docs = search_similar_vectors(conn, config, query_embedding, top_k=5)
        
        # Close database connection
        conn.close()
        
        if not similar_docs:
            return jsonify({
                'answer': 'No relevant information found in the knowledge base.',
                'references': []
            })
        
        # Generate answer using LLM
        logger.info("Generating answer...")
        answer = generate_answer_with_llm(question, similar_docs)
        
        # Format references for frontend
        references = [
            {
                'filename': doc['filename'],
                'text': doc['text'],
                'similarity': doc['similarity']
            }
            for doc in similar_docs
        ]
        
        logger.info("Query processed successfully")
        
        return jsonify({
            'answer': answer,
            'references': references
        })
        
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        return jsonify({'error': f'Unexpected error: {str(e)}'}), 500

@app.route('/', methods=['GET'])
def index():
    """Root endpoint with instructions"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Vector Chat Backend</title>
        <style>
            body { font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }
            h1 { color: #667eea; }
            .status { background: #d4edda; padding: 15px; border-radius: 5px; border-left: 4px solid #28a745; }
            code { background: #f4f4f4; padding: 2px 6px; border-radius: 3px; }
            .endpoint { background: #f8f9fa; padding: 10px; margin: 10px 0; border-radius: 5px; }
        </style>
    </head>
    <body>
        <h1>🤖 Vector Chat Backend Server</h1>
        <div class="status">
            <strong>✓ Server is running!</strong>
        </div>
        <h2>How to Use</h2>
        <p>This is the backend API server. To use the chat application:</p>
        <ol>
            <li>Open <code>index.html</code> in your web browser</li>
            <li>Or navigate to: <code>file:///path/to/your/project/index.html</code></li>
            <li>Configure your database connection in the UI</li>
            <li>Start chatting!</li>
        </ol>
        
        <h2>Available Endpoints</h2>
        <div class="endpoint">
            <strong>POST /query</strong><br>
            Process chat queries with vector search
        </div>
        <div class="endpoint">
            <strong>GET /health</strong><br>
            Health check endpoint
        </div>
        <div class="endpoint">
            <strong>GET /</strong><br>
            This page
        </div>
        
        <h2>Model Information</h2>
        <p>Embedding Model: <strong>all-MiniLM-L6-v2</strong></p>
        <p>Vector Dimensions: <strong>384</strong></p>
    </body>
    </html>
    """

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'model': 'all-MiniLM-L6-v2'})

if __name__ == '__main__':
    logger.info("Starting Flask server on port 5000...")
    app.run(host='0.0.0.0', port=5000, debug=True)

# Made with Bob
