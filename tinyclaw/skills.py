"""Skill loading system"""

import importlib.util
from pathlib import Path
from typing import Callable, Any
import yaml


class Skill:
    """Represents a skill with tools"""

    def __init__(self, name: str, path: Path):
        self.name = name
        self.path = path
        self.description: str = ""
        self.tools: dict[str, Callable] = {}
        self._load()

    def _load(self):
        """Load skill configuration and tools"""
        # Try different config file names
        config_file = None
        for name in ["skill.yml", "skill.yaml", "SKILL.yml", "SKILL.yaml"]:
            candidate = self.path / name
            if candidate.exists():
                config_file = candidate
                break

        if not config_file:
            return

        try:
            config = yaml.safe_load(config_file.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"⚠️  读取技能 {self.name} 配置失败：{e}")
            return

        self.description = config.get("description", "")

        # Load tools
        for tool in config.get("tools", []):
            tool_name = tool.get("name")
            handler = tool.get("handler")

            if not handler:
                continue

            # Try to load handler script
            handler_path = self.path / handler
            if not handler_path.exists():
                # Try with .py extension
                handler_path = self.path / f"{handler}.py"

            if handler_path.exists():
                func = self._load_handler(handler_path)
                if func:
                    self.tools[tool_name] = func

    def _load_handler(self, path: Path) -> Callable | None:
        """Dynamically load a Python handler"""
        try:
            spec = importlib.util.spec_from_file_location(
                f"skill_{self.name}_{path.stem}",
                path,
            )
            if not spec or not spec.loader:
                return None

            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            # Try common function names
            for func_name in ["execute", "run", "main", "call"]:
                if hasattr(module, func_name):
                    return getattr(module, func_name)

            # If module itself is callable
            if callable(module):
                return module

            return None

        except Exception as e:
            print(f"⚠️  加载技能 {self.name} 处理器失败：{e}")
            return None


def load_skills(skills_dir: Path) -> dict[str, Skill]:
    """
    Load all skills from directory

    Args:
        skills_dir: Directory containing skill folders

    Returns:
        Dictionary of skill_name -> Skill
    """
    skills = {}

    if not skills_dir.exists():
        return skills

    for skill_dir in skills_dir.iterdir():
        if not skill_dir.is_dir():
            continue

        # Check if it looks like a skill directory
        has_config = any(
            (skill_dir / name).exists()
            for name in ["skill.yml", "skill.yaml", "SKILL.yml", "SKILL.yaml"]
        )

        if has_config:
            skill = Skill(skill_dir.name, skill_dir)
            if skill.tools:  # Only add if it has tools
                skills[skill_dir.name] = skill

    return skills


def get_all_tools(skills: dict[str, Skill]) -> dict[str, tuple[Skill, Callable]]:
    """
    Get all tools from skills

    Returns:
        Dictionary of tool_name -> (skill, callable)
    """
    tools = {}
    for skill_name, skill in skills.items():
        for tool_name, func in skill.tools.items():
            full_name = f"{skill_name}.{tool_name}"
            tools[full_name] = (skill, func)
    return tools
