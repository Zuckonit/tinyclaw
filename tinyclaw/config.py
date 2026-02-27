"""Configuration management - loads from tinyclaw.json"""

import json
import os
from typing import Set, Optional, List, Dict, Any
from pathlib import Path
from pydantic import BaseModel, Field


class ModelSpec(BaseModel):
    """Model specification"""
    name: str
    temperature: float = 0.2
    max_tokens: int = 4096
    context_window: Optional[int] = None


class ProviderConfig(BaseModel):
    """Provider configuration"""
    type: str
    base_url: str
    api_key: Optional[str] = None
    models: Dict[str, ModelSpec]
    
    def resolve_env_vars(self):
        """Resolve ${VAR_NAME} patterns in api_key"""
        if self.api_key and self.api_key.startswith("${") and self.api_key.endswith("}"):
            env_var = self.api_key[2:-1]
            self.api_key = os.environ.get(env_var)


class ModelsConfig(BaseModel):
    """Models configuration"""
    default: str
    providers: Dict[str, ProviderConfig]
    
    def resolve_env_vars(self):
        """Resolve environment variables in all providers"""
        for provider in self.providers.values():
            provider.resolve_env_vars()
    
    def get_default_provider_and_model(self) -> tuple[str, str]:
        """Get default provider and model name"""
        parts = self.default.split(".", 1)
        if len(parts) == 2:
            return parts[0], parts[1]
        return "openai", self.default
    
    def get_model_config(self, model_id: str) -> tuple[ProviderConfig, ModelSpec]:
        """Get provider and model config by model_id"""
        parts = model_id.split(".", 1)
        provider_name = parts[0] if len(parts) == 2 else "openai"
        model_name = parts[1] if len(parts) == 2 else model_id
        
        if provider_name not in self.providers:
            raise ValueError(f"Unknown provider: {provider_name}")
        
        provider = self.providers[provider_name]
        if model_name not in provider.models:
            raise ValueError(f"Unknown model: {model_name}")
        
        return provider, provider.models[model_name]


class SecurityConfig(BaseModel):
    """Security configuration"""
    enabled: bool = True
    mode: str = "allowlist"
    timeout: int = 300
    allowlist: Set[str] = Field(default_factory=lambda: {
        "ls", "cat", "head", "tail", "wc", "grep", "find",
        "pwd", "whoami", "date", "echo", "mkdir", "cp", "mv",
        "git", "python", "python3", "node", "npm", "uv",
    })
    blocklist: Set[str] = Field(default_factory=lambda: {
        "sudo", "su", "pkexec", "nc", "netcat", "dd",
        "mkfs", "fdisk", "mount", "umount",
    })
    require_approval: Set[str] = Field(default_factory=set)
    max_output_size: int = 10240
    allow_network: bool = False
    allow_destructive: bool = False


class PathsConfig(BaseModel):
    """Path configuration"""
    claw_dir: str = ".claw"
    skills_dir: str = "./skills"
    memory_dir: str = "./.claw/memory"


class SessionConfig(BaseModel):
    """Session configuration"""
    max_iterations: int = 10
    stream: bool = True
    save_history: bool = True
    history_dir: str = "./.claw/history"


class UIConfig(BaseModel):
    """UI configuration"""
    theme: str = "dark"
    show_thought: bool = True
    show_tool_calls: bool = True
    show_token_count: bool = False
    compact_mode: bool = False


class Config(BaseModel):
    """TinyClaw configuration"""
    version: str = "1.0.0"
    identity: Optional[Dict[str, Any]] = None
    models: ModelsConfig
    security: SecurityConfig = Field(default_factory=SecurityConfig)
    paths: PathsConfig = Field(default_factory=PathsConfig)
    session: SessionConfig = Field(default_factory=SessionConfig)
    ui: UIConfig = Field(default_factory=UIConfig)
    logging: Optional[Dict[str, Any]] = None
    
    class Config:
        extra = "allow"
    
    @classmethod
    def load(cls, config_path: Optional[Path] = None) -> "Config":
        """Load configuration from tinyclaw.json"""
        candidates = [config_path] if config_path else [
            Path.cwd() / "tinyclaw.json",
            Path.cwd() / ".tinyclaw.json",
            Path.home() / ".tinyclaw" / "tinyclaw.json",
        ]
        
        config_file = next((c for c in candidates if c.exists()), None)
        
        if config_file:
            try:
                content = config_file.read_text(encoding="utf-8")
                data = json.loads(content)
                config = cls(**data)
                config.models.resolve_env_vars()
                return config
            except Exception as e:
                print(f"⚠️  Failed to load config: {e}")
                print("   Using default config...")
        
        return cls.get_default()
    
    @classmethod
    def get_default(cls) -> "Config":
        """Get default configuration"""
        return cls(
            version="1.0.0",
            models=ModelsConfig(
                default="openai.gpt-4o-mini",
                providers={
                    "openai": ProviderConfig(
                        type="openai",
                        base_url="https://api.openai.com/v1",
                        api_key=os.environ.get("OPENAI_API_KEY"),
                        models={
                            "gpt-4o-mini": ModelSpec(name="gpt-4o-mini"),
                            "gpt-4o": ModelSpec(name="gpt-4o"),
                        }
                    )
                }
            )
        )
    
    def get_claw_dir(self) -> Path:
        """Get claw directory"""
        return Path(self.paths.claw_dir)
    
    def get_skills_dir(self) -> Path:
        """Get skills directory"""
        return Path(self.paths.skills_dir)
    
    def get_memory_dir(self) -> Path:
        """Get memory directory"""
        return Path(self.paths.memory_dir)
    
    def get_model_for_completion(self, model_id: Optional[str] = None) -> tuple[str, Optional[str], Optional[str]]:
        """
        Get model string for LiteLLM completion
        
        Returns:
            (full_model_name, base_url, api_key)
        """
        if model_id:
            try:
                provider, model = self.models.get_model_config(model_id)
                return (f"{provider.type}/{model.name}", provider.base_url, provider.api_key)
            except ValueError:
                return model_id, None, None
        
        provider_name, model_name = self.models.get_default_provider_and_model()
        provider = self.models.providers.get(provider_name)
        
        if not provider:
            return f"{provider_name}/{model_name}", None, None
        
        model = provider.models.get(model_name)
        if not model:
            return f"{provider.type}/{model_name}", provider.base_url, provider.api_key
        
        return f"{provider.type}/{model.name}", provider.base_url, provider.api_key


# Global config instance
_config: Optional[Config] = None


def get_config(config_path: Optional[Path] = None) -> Config:
    """Get global configuration instance"""
    global _config
    if _config is None:
        _config = Config.load(config_path)
    return _config


def reload_config(config_path: Optional[Path] = None) -> Config:
    """Reload configuration"""
    global _config
    _config = Config.load(config_path)
    return _config
