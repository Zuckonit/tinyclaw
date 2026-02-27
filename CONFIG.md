# 🔧 TinyClaw Configuration

## Schema Design

The configuration uses a **provider-based model system** for maximum flexibility:

```json
{
  "models": {
    "default": "openai.gpt-4o-mini",
    "providers": {
      "provider-name": {
        "type": "provider-type",
        "base_url": "...",
        "api_key": "${ENV_VAR}",
        "models": {
          "model-id": {
            "name": "actual-model-name",
            "temperature": 0.2,
            "max_tokens": 4096
          }
        }
      }
    }
  }
}
```

---

## 📋 Configuration Examples

### **1. OpenAI (Default)**

```json
{
  "models": {
    "default": "openai.gpt-4o-mini",
    "providers": {
      "openai": {
        "type": "openai",
        "base_url": "https://api.openai.com/v1",
        "api_key": "${OPENAI_API_KEY}",
        "models": {
          "gpt-4o-mini": {
            "name": "gpt-4o-mini",
            "temperature": 0.2,
            "max_tokens": 4096
          },
          "gpt-4o": {
            "name": "gpt-4o",
            "temperature": 0.2,
            "max_tokens": 4096
          }
        }
      }
    }
  }
}
```

### **2. Multiple Providers**

```json
{
  "models": {
    "default": "openai.gpt-4o-mini",
    "providers": {
      "openai": {
        "type": "openai",
        "base_url": "https://api.openai.com/v1",
        "api_key": "${OPENAI_API_KEY}",
        "models": {
          "gpt-4o-mini": {"name": "gpt-4o-mini"},
          "gpt-4o": {"name": "gpt-4o"}
        }
      },
      "anthropic": {
        "type": "anthropic",
        "base_url": "https://api.anthropic.com",
        "api_key": "${ANTHROPIC_API_KEY}",
        "models": {
          "claude-sonnet-4": {"name": "claude-sonnet-4-20250514"},
          "claude-3-5-haiku": {"name": "claude-3-5-haiku-20241022"}
        }
      },
      "ollama": {
        "type": "ollama",
        "base_url": "http://localhost:11434",
        "models": {
          "qwen2.5-coder:7b": {"name": "qwen2.5-coder:7b"},
          "llama3.1:8b": {"name": "llama3.1:8b"}
        }
      }
    }
  }
}
```

### **3. Custom API Endpoint**

```json
{
  "models": {
    "default": "custom.my-model",
    "providers": {
      "custom": {
        "type": "openai",
        "base_url": "https://api.your-company.com/v1",
        "api_key": "${CUSTOM_API_KEY}",
        "models": {
          "my-model": {
            "name": "your-actual-model-name",
            "temperature": 0.2,
            "max_tokens": 4096
          }
        }
      }
    }
  }
}
```

### **4. Self-hosted vLLM**

```json
{
  "models": {
    "default": "vllm.llama3",
    "providers": {
      "vllm": {
        "type": "openai",
        "base_url": "http://localhost:8000/v1",
        "models": {
          "llama3": {
            "name": "meta-llama/Llama-3-8b",
            "temperature": 0.2,
            "max_tokens": 4096
          }
        }
      }
    }
  }
}
```

### **5. Environment Variable Resolution**

API keys support environment variable substitution:

```json
{
  "providers": {
    "openai": {
      "api_key": "${OPENAI_API_KEY}"
    },
    "anthropic": {
      "api_key": "${ANTHROPIC_API_KEY}"
    }
  }
}
```

At runtime, `${VAR_NAME}` is replaced with `process.env.VAR_NAME`.

---

## 🚀 Usage

### **Switch Models at Runtime**

```bash
# Use default model
uv run tinyclaw

# Use specific model
uv run tinyclaw ask "hello" -m anthropic.claude-sonnet-4

# Use Ollama
uv run tinyclaw ask "hello" -m ollama.qwen2.5-coder:7b
```

### **Model ID Format**

```
<provider>.<model>
```

Examples:
- `openai.gpt-4o-mini`
- `anthropic.claude-sonnet-4`
- `ollama.qwen2.5-coder:7b`
- `custom.my-model`

---

## ⚠️ Security

1. **Don't commit** tinyclaw.json to Git
2. **Use environment variables** for API keys
3. **Add to .gitignore**:
   ```
   tinyclaw.json
   ```

---

**Last Updated**: 2026-02-27
