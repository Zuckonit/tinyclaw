"""Agent with streaming - yields display events"""

from typing import Optional, List, Dict, Any
from pathlib import Path
import litellm
from rich.console import Console
import re
import json

from .config import Config
from .security import SecureShell
from .skills import load_skills, get_all_tools


class Agent:
    """TinyClaw Agent with streaming"""
    
    def __init__(self, config: Optional[Config] = None, model_override: Optional[str] = None):
        self.config = config or Config.load()
        self.console = Console()
        
        self.model_override = model_override if isinstance(model_override, str) else None
        model_name, base_url, api_key = self.config.get_model_for_completion(self.model_override)
        self.model_name = model_name
        self.base_url = base_url
        self.api_key = api_key
        
        self.shell = SecureShell(self.config)
        
        skills_dir = self.config.get_skills_dir()
        self.skills = load_skills(skills_dir)
        self.all_tools = get_all_tools(self.skills)
        
        self.system_prompt = self._build_system_prompt()
        self.tools_schema = self._build_tools_schema()
    
    def _load_markdown_file(self, path: Path) -> str:
        if not path.exists():
            return ""
        content = path.read_text(encoding="utf-8")
        content = re.sub(r'^---\n.*?\n---\n', '', content, flags=re.DOTALL)
        return content.strip()
    
    def _build_system_prompt(self) -> str:
        parts = []
        claw_dir = Path(".claw")
        
        for md_file in ["IDENTITY.md", "SOUL.md", "USER.md", "AGENTS.md", "TOOLS.md", "RULES.md"]:
            content = self._load_markdown_file(claw_dir / md_file)
            if content:
                parts.append(f"# {md_file.replace('.md', '')}\n\n{content}\n")
        
        if self.skills:
            skills = "\n## Available Skills\n\n"
            for skill_name, skill in self.skills.items():
                skills += f"**{skill_name}**:\n"
                for tool_name in skill.tools:
                    skills += f"- `{skill_name}.{tool_name}`\n"
            parts.append(skills)
        
        return "\n".join(parts)
    
    def _build_tools_schema(self) -> List[Dict[str, Any]]:
        tools = [{
            "type": "function",
            "function": {
                "name": "exec",
                "description": "Execute a shell command",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "command": {
                            "type": "string",
                            "description": "The shell command to execute"
                        }
                    },
                    "required": ["command"]
                }
            }
        }]
        
        for skill_name, skill in self.skills.items():
            for tool_name, func in skill.tools.items():
                tools.append({
                    "type": "function",
                    "function": {
                        "name": f"{skill_name}.{tool_name}",
                        "description": f"Tool {tool_name} from skill {skill_name}",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "arguments": {
                                    "type": "object",
                                    "description": "Tool arguments"
                                }
                            }
                        }
                    }
                })
        
        return tools
    
    def _execute_tool(self, name: str, args: dict) -> str:
        try:
            if name == "exec":
                if "command" not in args:
                    return "Error: Missing 'command' parameter"
                return self.shell.execute(args["command"])
            
            if name in self.all_tools:
                _, func = self.all_tools[name]
                return str(func(**args))
            
            return f"Unknown tool: {name}"
            
        except PermissionError as e:
            return f"Blocked by security: {e}"
        except TimeoutError as e:
            return f"Timeout: {e}"
        except Exception as e:
            return f"Failed: {type(e).__name__}: {e}"
    
    def run(self, prompt: str, max_iterations: int = 10):
        """Run agent with streaming - yields display events"""
        messages: List[Dict[str, Any]] = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": prompt},
        ]
        
        for iteration in range(max_iterations):
            yield {
                "type": "thinking",
                "content": f"Processing... (iteration {iteration + 1})"
            }
            
            try:
                completion_kwargs = {
                    "model": self.model_name,
                    "messages": messages,
                    "tools": self.tools_schema if self.tools_schema else None,
                    "tool_choice": "auto" if self.tools_schema else None,
                    "max_tokens": 2048,
                    "stream": True,
                }
                
                if self.base_url:
                    completion_kwargs["base_url"] = self.base_url
                if self.api_key:
                    completion_kwargs["api_key"] = self.api_key
                
                response_stream = litellm.completion(**completion_kwargs)
                
                full_content = ""
                current_tool_call = None
                
                for chunk in response_stream:
                    if chunk.choices and chunk.choices[0].delta:
                        delta = chunk.choices[0].delta
                        
                        if delta.content:
                            full_content += delta.content
                            yield {
                                "type": "content",
                                "content": delta.content
                            }
                        
                        if hasattr(delta, 'tool_calls') and delta.tool_calls:
                            for tc in delta.tool_calls:
                                if tc.function:
                                    if tc.function.name:
                                        tool_name = tc.function.name
                                        current_tool_call = {"name": tool_name, "args": ""}
                                        yield {
                                            "type": "tool_start",
                                            "tool_name": tool_name
                                        }
                                    
                                    if tc.function.arguments:
                                        if current_tool_call:
                                            current_tool_call["args"] += tc.function.arguments
                                            yield {
                                                "type": "tool_args",
                                                "args_chunk": tc.function.arguments
                                            }
                
                if current_tool_call and current_tool_call["name"]:
                    tool_name = current_tool_call["name"]
                    
                    try:
                        args = json.loads(current_tool_call["args"] or "{}")
                    except:
                        args = {}
                    
                    yield {
                        "type": "tool_executing",
                        "tool_name": tool_name,
                        "args": args
                    }
                    
                    result = self._execute_tool(tool_name, args)
                    
                    yield {
                        "type": "tool_result",
                        "tool_name": tool_name,
                        "args": args,
                        "result": result
                    }
                    
                    messages.append({
                        "role": "assistant",
                        "content": full_content,
                        "tool_calls": [{
                            "id": f"call_{iteration}",
                            "type": "function",
                            "function": {
                                "name": tool_name,
                                "arguments": json.dumps(args)
                            }
                        }]
                    })
                    messages.append({
                        "role": "tool", 
                        "content": result,
                        "tool_call_id": f"call_{iteration}"
                    })
                    
                elif full_content:
                    return
                    
            except Exception as e:
                yield {
                    "type": "error",
                    "content": str(e)
                }
                raise
