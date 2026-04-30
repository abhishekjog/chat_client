// Configuration state
let config = {
    host: '',
    port: '',
    username: '',
    password: '',
    database: '',
    schema: '',
    tablename: ''
};

// Load configuration from localStorage
function loadConfig() {
    const savedConfig = localStorage.getItem('dbConfig');
    if (savedConfig) {
        config = JSON.parse(savedConfig);
        populateConfigForm();
        showStatus('Configuration loaded', 'success');
    } else {
        showStatus('Please configure database connection', 'error');
        openConfig();
    }
}

// Populate config form with saved values
function populateConfigForm() {
    document.getElementById('host').value = config.host || '';
    document.getElementById('port').value = config.port || '';
    document.getElementById('username').value = config.username || '';
    document.getElementById('password').value = config.password || '';
    document.getElementById('database').value = config.database || '';
    document.getElementById('schema').value = config.schema || '';
    document.getElementById('tablename').value = config.tablename || '';
}

// Open configuration modal
function openConfig() {
    document.getElementById('configModal').classList.add('active');
    populateConfigForm();
}

// Close configuration modal
function closeConfig() {
    document.getElementById('configModal').classList.remove('active');
}

// Handle configuration form submission
document.getElementById('configForm').addEventListener('submit', function(e) {
    e.preventDefault();
    
    config = {
        host: document.getElementById('host').value,
        port: document.getElementById('port').value,
        username: document.getElementById('username').value,
        password: document.getElementById('password').value,
        database: document.getElementById('database').value,
        schema: document.getElementById('schema').value,
        tablename: document.getElementById('tablename').value
    };
    
    localStorage.setItem('dbConfig', JSON.stringify(config));
    closeConfig();
    showStatus('Configuration saved successfully', 'success');
});

// Show status message
function showStatus(message, type = 'info') {
    const statusBar = document.getElementById('statusBar');
    statusBar.innerHTML = `<div class="status ${type}">${message}</div>`;
    
    setTimeout(() => {
        statusBar.innerHTML = '';
    }, 5000);
}

// Add message to chat
function addMessage(content, isUser, references = null) {
    const chatArea = document.getElementById('chatArea');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${isUser ? 'user' : 'assistant'}`;
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    contentDiv.textContent = content;
    messageDiv.appendChild(contentDiv);
    
    if (references && references.length > 0) {
        const referencesDiv = document.createElement('div');
        referencesDiv.className = 'references';
        
        const title = document.createElement('h4');
        title.textContent = '📚 References:';
        referencesDiv.appendChild(title);
        
        references.forEach((ref, index) => {
            const refItem = document.createElement('div');
            refItem.className = 'reference-item';
            refItem.innerHTML = `
                <strong>${index + 1}. ${ref.filename}</strong>
                <span class="similarity">${(ref.similarity * 100).toFixed(1)}% match</span>
                <div style="margin-top: 5px; color: #666; font-size: 12px;">${ref.text.substring(0, 150)}...</div>
            `;
            referencesDiv.appendChild(refItem);
        });
        
        messageDiv.appendChild(referencesDiv);
    }
    
    chatArea.appendChild(messageDiv);
    chatArea.scrollTop = chatArea.scrollHeight;
}

// Handle key press in input
function handleKeyPress(event) {
    if (event.key === 'Enter') {
        sendMessage();
    }
}

// Send message to backend
async function sendMessage() {
    const input = document.getElementById('userInput');
    const sendBtn = document.getElementById('sendBtn');
    const question = input.value.trim();
    
    if (!question) return;
    
    // Check if configuration exists
    if (!config.host || !config.database) {
        showStatus('Please configure database connection first', 'error');
        openConfig();
        return;
    }
    
    // Add user message to chat
    addMessage(question, true);
    input.value = '';
    
    // Disable input while processing
    sendBtn.disabled = true;
    sendBtn.innerHTML = '<span class="loading"></span>';
    
    try {
        const response = await fetch('http://localhost:5000/query', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                question: question,
                config: config
            })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        if (data.error) {
            showStatus(data.error, 'error');
            addMessage('Sorry, I encountered an error processing your question. Please check the configuration and try again.', false);
        } else {
            addMessage(data.answer, false, data.references);
        }
    } catch (error) {
        console.error('Error:', error);
        showStatus('Failed to connect to server. Make sure the backend is running on port 5000.', 'error');
        addMessage('Sorry, I could not connect to the server. Please ensure the backend is running.', false);
    } finally {
        sendBtn.disabled = false;
        sendBtn.textContent = 'Send';
    }
}

// Initialize on page load
window.addEventListener('DOMContentLoaded', () => {
    loadConfig();
});

// Made with Bob
