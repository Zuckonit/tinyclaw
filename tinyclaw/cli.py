"""Command-line interface"""

import typer
from rich.console import Console

from .config import Config
from .agent import Agent
from .app import run as run_chat

app = typer.Typer(
    name="tinyclaw",
    help="🐾 TinyClaw - Minimal AI Agent",
    add_completion=False,
)
console = Console()


@app.command()
def ask(
    prompt: str = typer.Argument(..., help="Question to ask"),
    model: str = typer.Option(
        None,
        "--model", "-m",
        help="LLM model (e.g., openai.gpt-4o-mini)",
    ),
):
    """Execute single conversation"""
    try:
        config = Config.load()
        agent = Agent(config=config, model_override=model)
        result = agent.run(prompt, max_iterations=10)
        console.print(f"\n[bold green]✅[/] {result}")
    except Exception as e:
        console.print(f"\n[bold red]❌ Error: {type(e).__name__}: {e}[/]")
        raise typer.Exit(1)


@app.command()
def interactive(
    model: str = typer.Option(
        None,
        "--model", "-m",
        help="LLM model override",
    ),
):
    """Start interactive chat"""
    config = Config.load()
    run_chat(config=config, model_override=model)


@app.command()
def version():
    """Show version info"""
    from . import __version__
    console.print(f"🐾 TinyClaw v{__version__}")


@app.callback(invoke_without_command=True)
def main(ctx: typer.Context, version: bool = typer.Option(False, "--version", "-v", help="Show version")):
    """🐾 TinyClaw - Minimal AI Agent"""
    if ctx.invoked_subcommand is None:
        interactive()


if __name__ == "__main__":
    app()
