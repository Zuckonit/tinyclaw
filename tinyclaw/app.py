"""Chat interface with tool call logging"""

from rich.console import Console, Group
from rich.markdown import Markdown
from rich.prompt import Prompt
from rich.panel import Panel
from rich.live import Live
from rich.text import Text
from rich.rule import Rule
from rich.box import SIMPLE

from .config import Config
from .agent import Agent


def run(config: Config = None, model_override: str = None):
    """Run chat with detailed tool call logging"""
    console = Console()
    
    # Welcome
    console.print()
    console.print(Panel.fit(
        "[bold green]🐾 TinyClaw[/]\n[dim]Type 'exit' to quit[/]",
        border_style="green"
    ))
    console.print()
    
    # Initialize agent
    if config is None:
        config = Config.load()
    
    agent = Agent(config=config, model_override=model_override)
    
    # All display blocks (persistent)
    display_blocks = []
    
    # Chat loop
    while True:
        try:
            # Get user input
            user_input = Prompt.ask("\n[bold blue]👤 You[/]")
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                console.print("[dim]Goodbye![/]")
                break
            
            if not user_input.strip():
                continue
            
            # Add user message
            display_blocks.append(Text(f"👤 You: {user_input}", style="bold blue"))
            display_blocks.append(Rule(style="dim"))
            
            # Show all blocks so far
            console.print(Group(*display_blocks))
            
            # Streaming response
            console.print("[dim]🤖 Claw:[/]")
            
            # Track content for this turn
            current_response = ""
            tool_call_content = ""
            tool_calls_log = []  # Track all tool calls
            
            # Use Live for streaming current turn
            with Live(
                "",
                console=console,
                refresh_per_second=10,
                vertical_overflow="visible"
            ) as live:
                
                # Process streaming events
                for event in agent.run(user_input, max_iterations=10):
                    event_type = event.get("type")
                    
                    if event_type == "thinking":
                        content = Text(event["content"], style="dim italic")
                        live.update(content)
                    
                    elif event_type == "content":
                        current_response += event["content"]
                        # Show current response + tool calls
                        display_content = current_response
                        if tool_call_content:
                            display_content += "\n\n" + tool_call_content
                        live.update(Markdown(display_content))
                    
                    elif event_type == "tool_start":
                        tool_name = event["tool_name"]
                        tool_call_content = f"## 🔧 Tool Call: `{tool_name}`\n"
                        display_content = current_response + "\n\n" + tool_call_content
                        live.update(Markdown(display_content))
                        has_tool_call = True
                    
                    elif event_type == "tool_args":
                        args_chunk = event.get('args_chunk', '')
                        if "**Arguments:**" not in tool_call_content:
                            tool_call_content += f"\n**Arguments:**\n```json\n{args_chunk}\n```\n"
                        else:
                            import re
                            tool_call_content = re.sub(
                                r'\*\*Arguments:\*\*\n```json\n.*?\n```\n',
                                f'**Arguments:**\n```json\n{args_chunk}\n```\n',
                                tool_call_content,
                                flags=re.DOTALL
                            )
                        display_content = current_response + "\n\n" + tool_call_content
                        live.update(Markdown(display_content))
                    
                    elif event_type == "tool_executing":
                        tool_name = event["tool_name"]
                        args = event.get("args", {})
                        tool_call_content = f"## 🔧 Tool Call: `{tool_name}`\n\n"
                        tool_call_content += f"**Arguments:**\n```json\n{args}\n```\n\n"
                        tool_call_content += "**Executing...**\n"
                        display_content = current_response + "\n\n" + tool_call_content
                        live.update(Markdown(display_content))
                    
                    elif event_type == "tool_result":
                        # Complete tool call
                        tool_name = event["tool_name"]
                        result = event["result"]
                        args = event.get("args", {})
                        
                        # Format result
                        if len(result) > 500:
                            result = result[:500] + "\n... (truncated)"
                        
                        tool_call_content = f"## 🔧 Tool Call: `{tool_name}`\n\n"
                        tool_call_content += f"**Arguments:**\n```json\n{args}\n```\n\n"
                        tool_call_content += f"**Result:**\n```\n{result}\n```"
                        
                        # Update Live display
                        display_content = current_response + "\n\n" + tool_call_content
                        live.update(Markdown(display_content))
                        
                        # Log tool call for history
                        tool_calls_log.append({
                            "name": tool_name,
                            "args": args,
                            "result": result
                        })
                    
                    elif event_type == "error":
                        error_text = Text(f"❌ Error: {event['content']}", style="bold red")
                        live.update(error_text)
                
                # After streaming, add all content to persistent blocks
                if current_response:
                    display_blocks.append(Markdown(f"{current_response}"))
                
                # Add tool call log as separate persistent block
                if tool_calls_log:
                    log_content = "### 📋 Tool Call History\n\n"
                    for i, tool_call in enumerate(tool_calls_log, 1):
                        log_content += f"**{i}. Tool:** `{tool_call['name']}`\n\n"
                        log_content += f"**Arguments:**\n```json\n{tool_call['args']}\n```\n\n"
                        
                        # Format result
                        result = tool_call['result']
                        if len(result) > 500:
                            result = result[:500] + "\n... (truncated)"
                        log_content += f"**Result:**\n```\n{result}\n```\n\n"
                        log_content += "---\n\n"
                    
                    display_blocks.append(Markdown(log_content))
                    display_blocks.append(Rule(style="dim"))
            
            # Clear Live and show all blocks
            console.print()
            
        except KeyboardInterrupt:
            console.print("\n[dim]Interrupted. Type 'exit' to quit.[/]")
        except Exception as e:
            console.print(f"\n[bold red]❌ Error: {e}[/]\n")
