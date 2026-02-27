# TinyClaw

🐾 **Minimal AI Agent** - Inspired by OpenClaw

## Features

- ✅ **Minimal Design** - ~700 lines of core code
- ✅ **Secure Execution** - Command whitelist/blacklist + timeout
- ✅ **Skills System** - Extensible skill/tool definitions
- ✅ **TUI Interface** - Modern terminal UI based on Textual
- ✅ **CLI Support** - Single command execution
- ✅ **Multi-LLM** - OpenAI/Anthropic/Ollama via LiteLLM

## Quick Start

### 1. Install

```bash
cd tinyclaw
uv sync
source .venv/bin/activate
```

### 2. Set API Key

```bash
# Option 1: Environment variable (recommended)
export OPENAI_API_KEY="sk-..."

# Option 2: Edit tinyclaw.json directly
vim tinyclaw.json  # Replace ${OPENAI_API_KEY} with your actual key
```

### 3. Run

```bash
# Interactive mode (TUI)
uv run tinyclaw

# Single question
uv run tinyclaw ask "list files"

# With custom model
uv run tinyclaw ask "hello" -m openai.gpt-4o
```

## Configuration

### tinyclaw.json

All configuration is in `tinyclaw.json`:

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
          "gpt-4o-mini": {"name": "gpt-4o-mini"}
        }
      }
    }
  }
}
```

### Model Format

```
<provider>.<model>
```

Examples:
- `openai.gpt-4o-mini`
- `anthropic.claude-sonnet-4`
- `ollama.qwen2.5-coder:7b`

## Security

Default protections:
- **Command whitelist** - 64+ known safe commands
- **Command blacklist** - 25+ dangerous commands (sudo, dd, etc.)
- **Timeout** - 300 seconds
- **Require approval** - 17+ patterns (rm -rf, git push --force)

⚠️ **Warning**: Never let AI execute untrusted code!

## Project Structure

```
tinyclaw/
├── tinyclaw/           # Core code
│   ├── agent.py        # Agent loop
│   ├── app.py          # TUI app
│   ├── cli.py          # CLI
│   ├── config.py       # Config
│   └── security.py     # Security
├── skills/             # Skills directory
├── .claw/              # Claw data directory
├── tinyclaw.json       # Configuration
└── pyproject.toml      # Project config
```

## Dependencies

- **litellm** - Unified LLM API
- **sh** - Shell execution
- **textual** - TUI framework
- **typer** - CLI framework
- **pydantic** - Configuration

## License

MIT License
