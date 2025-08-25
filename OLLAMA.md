# Ollama Integration Guide

This guide explains how to use your converted GGUF models with Ollama for local inference.

## Overview

After converting a HuggingFace model to GGUF format using CroissantLLM, you can use Ollama to serve the model locally for chat, completion, and other tasks.

## Prerequisites

1. Install Ollama from [ollama.ai](https://ollama.ai)
2. Have a GGUF model file converted with CroissantLLM

## Creating a Model in Ollama

### Step 1: Create a Modelfile

Create a `Modelfile` to define your model configuration:

```dockerfile
FROM ./path/to/your/model.gguf

TEMPLATE """{{ if .System }}<|im_start|>system
{{ .System }}<|im_end|>
{{ end }}{{ if .Prompt }}<|im_start|>user
{{ .Prompt }}<|im_end|>
{{ end }}<|im_start|>assistant
"""

PARAMETER stop "<|im_end|>"
PARAMETER temperature 0.7
PARAMETER top_p 0.9
PARAMETER top_k 40
```

### Step 2: Create the Model

Use the `ollama create` command to register your model:

```bash
# Create model from Modelfile
ollama create my-croissant-model -f Modelfile

# Or directly from GGUF file with default settings
ollama create my-croissant-model -f ./path/to/model.gguf
```

## Running the Model

### Interactive Chat

Start an interactive chat session:

```bash
ollama run my-croissant-model
```

### API Server

Run Ollama as an API server:

```bash
# Start the server (runs on http://localhost:11434)
ollama serve
```

Then use the API:

```bash
# Chat completion
curl http://localhost:11434/api/chat -d '{
  "model": "my-croissant-model",
  "messages": [
    {
      "role": "user",
      "content": "Hello, how are you?"
    }
  ]
}'

# Text completion
curl http://localhost:11434/api/generate -d '{
  "model": "my-croissant-model",
  "prompt": "The capital of France is"
}'
```

## Advanced Configuration

### Custom Modelfile Parameters

Customize your model behavior by editing the Modelfile:

```dockerfile
FROM ./model.gguf

# Model metadata
PARAMETER temperature 0.8
PARAMETER top_p 0.95
PARAMETER top_k 50
PARAMETER repeat_penalty 1.1
PARAMETER num_ctx 4096

# Custom system prompt
SYSTEM """You are a helpful AI assistant created from a model converted with CroissantLLM."""

# Chat template (adjust based on your model's format)
TEMPLATE """{{ if .System }}<|system|>
{{ .System }}
{{ end }}{{ if .Prompt }}<|user|>
{{ .Prompt }}
{{ end }}<|assistant|>
"""

# Stop sequences
PARAMETER stop "<|user|>"
PARAMETER stop "<|system|>"
```

### Model Management

```bash
# List all models
ollama list

# Show model information
ollama show my-croissant-model

# Remove a model
ollama rm my-croissant-model

# Pull updates (for official models)
ollama pull my-croissant-model
```

## Integration Examples

### Python Client

```python
import requests
import json

def chat_with_model(prompt, model_name="my-croissant-model"):
    response = requests.post(
        'http://localhost:11434/api/generate',
        json={
            "model": model_name,
            "prompt": prompt,
            "stream": False
        }
    )
    return response.json()['response']

# Usage
result = chat_with_model("Explain quantum computing in simple terms")
print(result)
```

### Node.js Client

```javascript
const ollama = require('ollama');

async function chatWithModel(prompt) {
    const response = await ollama.chat({
        model: 'my-croissant-model',
        messages: [{ role: 'user', content: prompt }],
    });
    return response.message.content;
}

// Usage
chatWithModel("Write a Python function to calculate fibonacci numbers")
    .then(console.log);
```

## Troubleshooting

### Common Issues

1. **Model not found**: Ensure you've created the model with `ollama create`
2. **GGUF file not found**: Check the path in your Modelfile
3. **Poor performance**: Adjust temperature and sampling parameters
4. **Memory issues**: Use a smaller quantized version of your model

### Performance Optimization

```dockerfile
# In your Modelfile
PARAMETER num_gpu 1          # Use GPU if available
PARAMETER num_thread 8       # Adjust based on CPU cores
PARAMETER num_ctx 2048       # Reduce context size if needed
```

### Checking Model Status

```bash
# Check if Ollama is running
ollama ps

# View logs
ollama logs

# Check system resources
ollama show my-croissant-model --verbose
```

## Best Practices

1. **Model Naming**: Use descriptive names that include the base model and quantization
2. **Version Control**: Keep your Modelfiles in version control
3. **Resource Management**: Monitor CPU/GPU usage and adjust parameters accordingly
4. **Testing**: Test your model with various prompts before deployment
5. **Documentation**: Document your model's capabilities and limitations

## Complete Workflow Example

Here's a complete example from CroissantLLM conversion to Ollama deployment:

```bash
# 1. Convert model with CroissantLLM
python convert_model.py --model-id "microsoft/DialoGPT-medium"

# 2. Create Modelfile
cat > Modelfile << EOF
FROM ./microsoft--DialoGPT-medium/ggml-model-q4_0.gguf
PARAMETER temperature 0.7
PARAMETER top_p 0.9
SYSTEM "You are a conversational AI assistant."
EOF

# 3. Create Ollama model
ollama create dialogpt-medium -f Modelfile

# 4. Test the model
ollama run dialogpt-medium
```

This workflow gives you a complete pipeline from HuggingFace model to local Ollama deployment.