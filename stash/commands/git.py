from pathlib import Path
import typer
from rich.console import Console
import subprocess

console = Console()

from stash.commands.projects import load_projects

app = typer.Typer(help="Manage Git repositories for your projects.")

def get_project_path(name:str) -> Path:
    data = load_projects()
    project = data["projects"].get(name)
    
    
    if project is None:
        raise typer.BadParameter(
            f"Project '{name}' is not registered."
        )
        
    path = Path(project["path"])
    
    if not path.is_dir():
        raise typer.BadParameter(
            f"Project directory doesn't exist: {path}"
        )
    
    return path


def get_git_status(path:Path) -> None:
    result = subprocess.run(
        ["git","-C",str(path),"status","--short","--branch"],
        capture_output=True,
        text=True
    )
    
    if result.returncode != 0:
        console.print(f"[red]Git Error:[/red] {result.stderr.strip()}")
        raise typer.Exit(code=0)
    
    console.print(result.stdout.strip() or "working tree clean.")
    
    
@app.command("status")
def status_command(
    project: str = typer.Argument(...,help="Registered project name")
):
    path = get_project_path(project)
    get_git_status(path)

@app.command("init")
def init_command(
    project:str = typer.Argument(...,help="Registered project name")
):
    path = get_project_path(project)
    
    result = subprocess.run(
        ["git","-C",str(path),"init"],
        capture_output=True,
        text=True
    )
    
    if result.returncode !=0:
        console.print(f"[red]Git error:[/red] {result.stderr.strip()}")
        raise typer.Exit(code=0)
    
    console.print(f"[green]✓[/green] Git initialized in [bold]{project}[/bold]")
    
@app.command("add")
def add_command(
    project:str = typer.Argument(...,help="Registered project name")
):
    path = get_project_path(project)
    
    result = subprocess.run(
        ["git","-C",str(path),"add","."],
        capture_output=True,
        text=True
    )
    
    if result.returncode != 0:
        console.print(f"[red]Git error:[/red] {result.stderr.strip()}")
        raise typer.Exit(code=0)
    
    console.print(f"[green]✓[/green] Changes staged for [bold]{project}[/bold]")
    
    
@app.command("commit")
def commit_command(
    project: str = typer.Argument(...,help="Registered project name."),
    message:str = typer.Option(
        ...,
        "--message",
        "-m",
        help="Commit message"
    )
):
    path = get_project_path(project)
    
    result = subprocess.run(
        ["git","-C",str(path),"commit","-m",message],
        capture_output=True,
        text=True
    )
    
    
    if result.returncode != 0:
        console.print(f"[red]Git error:[/red] {result.stderr.strip()}")
        raise typer.Exit(code=1)

    console.print(result.stdout.strip())