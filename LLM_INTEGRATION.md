# LLM Integration Guide

The current implementation returns a placeholder message instead of AI-generated answers. To enable actual LLM-powered answer generation, follow one of these integration options:

## Option 1: OpenAI Integration (Recommended)

### 1. Install OpenAI library
```bash
pip install openai
```

### 2. Set API Key
```bash
export OPENAI_API_KEY='your-api-key-here'
```

### 3. Update server.py

Replace the `generate_answer_with_llm` function in `server.py` with:

```python
import os
import openai

def generate_answer_with_llm(question: str, context_docs: List[Dict]) -> str:
    """Generate answer using OpenAI based on retrieved context"""
    try:
        if not context_docs or context_docs[0]['similarity'] < 0.3:
            return "I couldn't find relevant information in the knowledge base to answer your question."
        
        # Build context from top 3 documents
        context = "\n\n".join([
            f"Document {i+1}:\n{doc['text'][:1000]}"
            for i, doc in enumerate(context_docs[:3])
        ])
        
        # Call OpenAI API
        client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        response = client.chat.completions.create(
            model="gpt-4",  # or "gpt-3.5-turbo" for faster/cheaper
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful assistant. Answer questions based only on the provided context. Be concise and accurate."
                },
                {
                    "role": "user",
                    "content": f"Context:\n{context}\n\nQuestion: {question}\n\nProvide a clear, concise answer based on the context above."
                }
            ],
            temperature=0.7,
            max_tokens=500
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        logger.error(f"LLM error: {str(e)}")
        return "I encountered an error generating the answer. Please try again."
```

## Option 2: Anthropic Claude Integration

### 1. Install Anthropic library
```bash
pip install anthropic
```

### 2. Set API Key
```bash
export ANTHROPIC_API_KEY='your-api-key-here'
```

### 3. Update server.py

```python
import os
import anthropic

def generate_answer_with_llm(question: str, context_docs: List[Dict]) -> str:
    """Generate answer using Anthropic Claude based on retrieved context"""
    try:
        if not context_docs or context_docs[0]['similarity'] < 0.3:
            return "I couldn't find relevant information in the knowledge base to answer your question."
        
        context = "\n\n".join([
            f"Document {i+1}:\n{doc['text'][:1000]}"
            for i, doc in enumerate(context_docs[:3])
        ])
        
        client = anthropic.Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))
        message = client.messages.create(
            model="claude-3-sonnet-20240229",
            max_tokens=500,
            messages=[
                {
                    "role": "user",
                    "content": f"Context:\n{context}\n\nQuestion: {question}\n\nProvide a clear, concise answer based only on the context above."
                }
            ]
        )
        
        return message.content[0].text
        
    except Exception as e:
        logger.error(f"LLM error: {str(e)}")
        return "I encountered an error generating the answer. Please try again."
```

## Option 3: Local LLM (Ollama)

### 1. Install Ollama
Visit https://ollama.ai and install Ollama

### 2. Pull a model
```bash
ollama pull llama2
```

### 3. Install requests library
```bash
pip install requests
```

### 4. Update server.py

```python
import requests

def generate_answer_with_llm(question: str, context_docs: List[Dict]) -> str:
    """Generate answer using local Ollama LLM"""
    try:
        if not context_docs or context_docs[0]['similarity'] < 0.3:
            return "I couldn't find relevant information in the knowledge base to answer your question."
        
        context = "\n\n".join([
            f"Document {i+1}:\n{doc['text'][:1000]}"
            for i, doc in enumerate(context_docs[:3])
        ])
        
        prompt = f"""Context:
{context}

Question: {question}

Provide a clear, concise answer based only on the context above."""
        
        response = requests.post(
            'http://localhost:11434/api/generate',
            json={
                'model': 'llama2',
                'prompt': prompt,
                'stream': False
            }
        )
        
        return response.json()['response']
        
    except Exception as e:
        logger.error(f"LLM error: {str(e)}")
        return "I encountered an error generating the answer. Please try again."
```

## Testing Your Integration

After implementing one of the above options:

1. Restart the backend server
2. Open the chat interface
3. Ask a question
4. You should now see AI-generated answers instead of the placeholder message

## Cost Considerations

- **OpenAI GPT-4**: ~$0.03 per 1K tokens (high quality)
- **OpenAI GPT-3.5-turbo**: ~$0.002 per 1K tokens (fast, cheaper)
- **Anthropic Claude**: ~$0.015 per 1K tokens (good balance)
- **Local Ollama**: Free (runs on your hardware)

## Best Practices

1. **Context Length**: Limit context to top 3-5 most relevant documents
2. **Token Limits**: Set appropriate max_tokens to control costs
3. **Error Handling**: Always wrap LLM calls in try-except blocks
4. **Caching**: Consider caching responses for identical questions
5. **Rate Limiting**: Implement rate limiting for production use

## Environment Variables

Create a `.env` file in your project root:

```bash
# For OpenAI
OPENAI_API_KEY=sk-...

# For Anthropic
ANTHROPIC_API_KEY=sk-ant-...

# For custom endpoints
LLM_API_URL=http://localhost:11434
```

Then load it in server.py:
```python
from dotenv import load_dotenv
load_dotenv()
```

Install python-dotenv:
```bash
pip install python-dotenv