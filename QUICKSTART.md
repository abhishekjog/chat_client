# Quick Start Guide

Get your Vector Chat Application running in 5 minutes!

## Prerequisites

- Python 3.8 or higher installed
- Access to a Netezza database with vector embeddings

## Step 1: Install Dependencies

The startup scripts will automatically create a virtual environment and install dependencies.

### On macOS/Linux:
```bash
./start.sh
```

### On Windows:
```batch
start.bat
```

Or manually with virtual environment:
```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # On macOS/Linux
# OR
venv\Scripts\activate.bat  # On Windows

# Install dependencies
pip install -r requirements.txt
```

## Step 2: Start the Backend Server

If you didn't use the startup scripts:

```bash
python server.py
```

You should see:
```
Loading embedding model...
Embedding model loaded successfully
Starting Flask server on port 5000...
```

## Step 3: Open the Frontend

**IMPORTANT:** The backend runs on port 5000, but you access the chat interface through the HTML file, NOT through http://localhost:5000

**Option 1 - Direct File Access (Simplest):**
1. Open `index.html` directly in your web browser
2. Double-click the file or drag it into your browser

**Option 2 - Local Web Server:**
```bash
# In a NEW terminal (keep backend running)
python -m http.server 8000
```
Then navigate to `http://localhost:8000`

**Note:** If you visit `http://localhost:5000`, you'll see a status page confirming the backend is running, but the actual chat interface is in `index.html`.

## Step 4: Configure Database Connection

1. Click the **⚙️ Configure** button in the top-right corner
2. Fill in your Netezza database details:
   - **Host**: Your database server address
   - **Port**: Usually 5480 for Netezza
   - **Username**: Your database username
   - **Password**: Your database password
   - **Database**: Database name
   - **Schema**: Schema containing your table
   - **Table Name**: Name of your embeddings table

3. Click **Save Configuration**

## Step 5: Start Chatting!

Type a question in the input box and press Enter or click Send.

Example questions:
- "What information do you have about [topic]?"
- "Explain the main concepts in the documents"
- "What does the data say about [subject]?"

## Expected Table Schema

Your Netezza table should have this structure:

```sql
CREATE TABLE your_schema.your_table (
    idx INTEGER,
    file_name VARCHAR(255),
    plain_text TEXT,
    embeddings TEXT  -- Comma-separated float values
);
```

## Troubleshooting

### "Failed to connect to server"
- Make sure the backend is running on port 5000
- Check the terminal for error messages

### "Please configure database connection first"
- Click the Configure button and enter your database details

### "No relevant information found"
- Check that your table has data with embeddings
- Verify the table name and schema are correct

### Import errors when starting server
- Run: `pip install -r requirements.txt`
- Make sure you're using Python 3.8+

## What Happens Behind the Scenes

1. Your question is converted to a 384-dimensional vector using the all-MiniLM-L6-v2 model
2. The system queries your Netezza database for all records with embeddings
3. Cosine similarity is calculated between your question and each stored embedding
4. The top 5 most similar documents are retrieved
5. An answer is generated based on the most relevant context
6. Results are displayed with similarity scores and references

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Customize the UI in `index.html` and `app.js`
- Enhance the LLM integration in `server.py`
- Add authentication for production use

## Need Help?

Check the main README.md file for:
- Detailed API documentation
- Architecture overview
- Advanced configuration options
- Security considerations

---

Happy chatting! 🚀