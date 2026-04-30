# Vector Chat Application

A standalone web application that uses vector embeddings and similarity search to answer questions based on a knowledge base stored in a Netezza database.

## Features

- 🤖 **Vector-based Search**: Uses all-MiniLM-L6-v2 model for generating embeddings
- 💬 **Interactive Chat Interface**: Clean, modern UI for asking questions
- 📚 **Reference Display**: Shows top 5 most relevant documents with similarity scores
- 🔒 **Secure Configuration**: Database credentials stored locally in browser
- 🎯 **Cosine Similarity**: Accurate vector matching for relevant results

## Architecture

### Frontend
- **HTML/CSS/JavaScript**: Responsive single-page application
- **Local Storage**: Secure storage of database configuration
- **Real-time Chat**: Interactive messaging interface

### Backend
- **Flask**: Python web server
- **Sentence Transformers**: all-MiniLM-L6-v2 embedding model
- **nzpy**: Netezza database connector
- **NumPy**: Vector operations and similarity calculations

## Database Schema

The application expects a table with the following schema:

```sql
CREATE TABLE your_schema.your_table (
    idx INTEGER,
    file_name VARCHAR,
    plain_text TEXT,
    embeddings TEXT  -- Stored as comma-separated values or array
);
```

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Access to a Netezza database with the required table

### Setup Steps

1. **Clone or download the project files**

2. **Create and activate virtual environment** (recommended):
   ```bash
   # Create virtual environment
   python3 -m venv venv
   
   # Activate it
   source venv/bin/activate  # On macOS/Linux
   # OR
   venv\Scripts\activate.bat  # On Windows
   ```

3. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Start the backend server**:
   
   **Using startup scripts (recommended - handles venv automatically):**
   ```bash
   ./start.sh        # On macOS/Linux
   start.bat         # On Windows
   ```
   
   **Or manually:**
   ```bash
   python server.py
   ```
   
   The server will start on `http://localhost:5000`

5. **Open the frontend**:
   
   **IMPORTANT:** The backend API runs on port 5000, but you access the chat interface through `index.html`, NOT by visiting http://localhost:5000
   
   **Option A - Direct File Access (Recommended):**
   - Simply open `index.html` in your web browser
   - Double-click the file or drag it into your browser
   
   **Option B - Local Web Server:**
   ```bash
   # In a NEW terminal window (keep backend running)
   python -m http.server 8000
   ```
   Then navigate to `http://localhost:8000`
   
   **Note:** Visiting `http://localhost:5000` shows a backend status page, not the chat interface.

## Configuration

1. Click the **⚙️ Configure** button in the top-right corner
2. Enter your Netezza database credentials:
   - **Host**: Database server hostname or IP
   - **Port**: Database port (typically 5480)
   - **Username**: Database username
   - **Password**: Database password
   - **Database**: Database name
   - **Schema**: Schema name
   - **Table Name**: Name of the table containing embeddings

3. Click **Save Configuration**

The configuration is stored in your browser's local storage and persists across sessions.

## Usage

1. **Configure the database connection** (first time only)
2. **Type your question** in the input field at the bottom
3. **Press Enter** or click **Send**
4. **View the answer** along with relevant references and similarity scores

### Example Questions

- "What is the main topic discussed in the documents?"
- "Explain the key concepts mentioned"
- "What information is available about [specific topic]?"

## How It Works

1. **Question Processing**:
   - User enters a question in the chat interface
   - Question is sent to the Flask backend

2. **Embedding Generation**:
   - The question is converted to a 384-dimensional vector using all-MiniLM-L6-v2

3. **Vector Search** (Optimized with Netezza):
   - Backend connects to Netezza database
   - Uses Netezza's native cosine distance operator `<=>` for efficient similarity search
   - Query: `SELECT ... ORDER BY embedding <=> '[query_vector]'::vector LIMIT 5`
   - Returns top 5 most similar documents directly from database
   - **Performance**: Database-level vector operations (no need to fetch all embeddings)

4. **Answer Generation**:
   - LLM processes the retrieved context
   - Generates a coherent answer based on the most relevant documents
   - Returns answer with references

5. **Display**:
   - Answer is displayed in the chat interface
   - References shown with similarity scores and text snippets

## API Endpoints

### POST /query
Process a user question and return an answer with references.

**Request Body**:
```json
{
  "question": "Your question here",
  "config": {
    "host": "database-host",
    "port": "5480",
    "username": "user",
    "password": "pass",
    "database": "dbname",
    "schema": "schema",
    "tablename": "table"
  }
}
```

**Response**:
```json
{
  "answer": "Generated answer text",
  "references": [
    {
      "filename": "document.txt",
      "text": "Relevant text snippet",
      "similarity": 0.85
    }
  ]
}
```

### GET /health
Health check endpoint.

**Response**:
```json
{
  "status": "healthy",
  "model": "all-MiniLM-L6-v2"
}
```

## File Structure

```
.
├── index.html          # Frontend HTML interface
├── app.js             # Frontend JavaScript logic
├── server.py          # Backend Flask server
├── requirements.txt   # Python dependencies
└── README.md         # This file
```

## Troubleshooting

### Backend won't start
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check if port 5000 is available
- Verify Python version is 3.8+

### Cannot connect to database
- Verify database credentials in configuration
- Check network connectivity to Netezza server
- Ensure database user has SELECT permissions on the table

### No results returned
- Verify the table contains data with embeddings
- Check that embeddings are stored in the correct format
- Ensure the embedding column is not NULL

### CORS errors
- Make sure the Flask server is running
- Check that flask-cors is installed
- Verify the frontend is accessing the correct backend URL

## Performance Considerations

- **Embedding Model**: Loaded once at startup for efficiency
- **Database Queries**: Uses Netezza's native `<=>` cosine distance operator for optimal performance
- **Vector Operations**: Performed at database level, eliminating need to fetch all embeddings
- **Indexing**: Netezza handles vector indexing internally for fast similarity search
- **Caching**: Consider implementing caching for frequently asked questions

## Security Notes

- Database credentials are stored in browser's local storage
- Use HTTPS in production
- Consider implementing authentication for the backend API
- Never commit credentials to version control

## Future Enhancements

- Integration with advanced LLMs (OpenAI GPT, Anthropic Claude)
- Caching layer for improved performance
- Vector database indexing for faster searches
- User authentication and session management
- Query history and favorites
- Export conversation feature
- Multi-language support

## License

This project is provided as-is for educational and development purposes.

## Support

For issues or questions, please check the troubleshooting section or review the code comments for implementation details.