# Ollama Setup Guide

This application uses Ollama for local LLM-powered answer generation. Follow these steps to set it up.

## Step 1: Install Ollama

### macOS
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

Or download from: https://ollama.com/download/mac

### Linux
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

### Windows
Download the installer from: https://ollama.com/download/windows

## Step 2: Start Ollama Service

```bash
ollama serve
```

This starts the Ollama API server on `http://localhost:11434`

**Note:** Keep this terminal window open while using the chat application.

## Step 3: Pull a Model

In a new terminal, pull a model. Recommended options:

### Llama 2 (Default - 3.8GB)
```bash
ollama pull llama2
```

### Llama 3 (Better quality - 4.7GB)
```bash
ollama pull llama3
```

### Mistral (Fast and efficient - 4.1GB)
```bash
ollama pull mistral
```

### Phi-2 (Lightweight - 1.7GB)
```bash
ollama pull phi
```

## Step 4: Configure the Application (Optional)

By default, the application uses:
- **URL**: `http://localhost:11434`
- **Model**: `llama2`

To use a different model or URL, set environment variables:

```bash
export OLLAMA_URL=http://localhost:11434
export OLLAMA_MODEL=llama3
```

Or add to your `.env` file:
```
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama3
```

## Step 5: Start the Application

```bash
./start.sh  # macOS/Linux
start.bat   # Windows
```

## Verify Ollama is Running

Test the Ollama API:
```bash
curl http://localhost:11434/api/generate -d '{
  "model": "llama2",
  "prompt": "Hello, how are you?",
  "stream": false
}'
```

You should see a JSON response with the generated text.

## Model Comparison

| Model | Size | Speed | Quality | Best For |
|-------|------|-------|---------|----------|
| llama2 | 3.8GB | Medium | Good | General use (default) |
| llama3 | 4.7GB | Medium | Better | Higher quality answers |
| mistral | 4.1GB | Fast | Good | Quick responses |
| phi | 1.7GB | Very Fast | Decent | Limited resources |

## Troubleshooting

### "Cannot connect to Ollama"
- Ensure Ollama is running: `ollama serve`
- Check if port 11434 is available
- Verify with: `curl http://localhost:11434`

### "Model not found"
- Pull the model first: `ollama pull llama2`
- List available models: `ollama list`

### Slow responses
- Use a smaller model like `phi`
- Reduce context length in server.py
- Ensure sufficient RAM (8GB+ recommended)

### Out of memory
- Use a smaller model
- Close other applications
- Reduce `num_predict` in server.py

## Advanced Configuration

### Custom Model Parameters

Edit `server.py` to customize Ollama parameters:

```python
response = requests.post(
    f'{ollama_url}/api/generate',
    json={
        'model': ollama_model,
        'prompt': prompt,
        'stream': False,
        'options': {
            'temperature': 0.7,      # Creativity (0-1)
            'num_predict': 500,      # Max tokens
            'top_k': 40,             # Sampling parameter
            'top_p': 0.9,            # Nucleus sampling
        }
    }
)
```

### Using Multiple Models

You can switch models dynamically by setting the environment variable:

```bash
# Use Llama 3 for this session
export OLLAMA_MODEL=llama3
./start.sh

# Or use Mistral
export OLLAMA_MODEL=mistral
./start.sh
```

## Performance Tips

1. **First run is slow**: Model loads into memory on first use
2. **Keep Ollama running**: Faster subsequent requests
3. **Use SSD**: Significantly faster model loading
4. **Sufficient RAM**: 8GB minimum, 16GB+ recommended
5. **GPU acceleration**: Ollama automatically uses GPU if available

## Uninstalling

### macOS/Linux
```bash
sudo rm /usr/local/bin/ollama
sudo rm -rf /usr/local/lib/ollama
```

### Windows
Use the Windows uninstaller or remove from Programs & Features

## Resources

- Official Website: https://ollama.com
- Model Library: https://ollama.com/library
- GitHub: https://github.com/ollama/ollama
- Documentation: https://github.com/ollama/ollama/blob/main/docs/api.md