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
    
@app.command("remote")
def remote_command(
    project:str = typer.Argument(...,help="Registered project name."),
    remote_url:str | None = typer.Option(
        None,"--set",help="Add or update remote url."
    ),
    remove:bool = typer.Option(
        False,"--remove",help="Remove the origin remote."
    )
):
    path = get_project_path(project)
    
    if remove:
        result = subprocess.run(
            ["git","-C",str(path),"remote","remove","origin"],
            capture_output = True,
            text=True
        )
    elif remote_url:
        result = subprocess.run(
            ["git","-C",str(path),"get-url","origin"],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            command = ["git", "-C", str(path), "remote", "set-url", "origin", remote_url]
        else:
            command = ["git", "-C", str(path), "remote", "add", "origin", remote_url]

        result = subprocess.run(command, capture_output=True, text=True)
        
    else:
        result = subprocess.run(
            ["git","-C",str(path),"remote","-v"],
            capture_output=True,
            text=True
        )
    
        if result.returncode != 0:
            console.print(f"[red]Git error:[/red] {result.stderr.strip()}")
            raise typer.Exit(code=1)

        if not result.stdout.strip():
            console.print(
                f"[yellow]No remote configured for {project}.[/yellow]"
            )
            return
    
    console.print(result.stdout.strip())
    

@app.command("push")
def push_command(
    project: str = typer.Argument(..., help="Registered project name."),
    branch: str | None = typer.Option(
        None,
        "--branch",
        "-b",
        help="Branch to push."
    )
):
    path = get_project_path(project)

    
    remote_check = subprocess.run(
        ["git", "-C", str(path), "remote", "get-url", "origin"],
        capture_output=True,
        text=True
    )

    if remote_check.returncode != 0:
        console.print(
            f"[yellow]No remote configured for {project}.[/yellow]"
        )
        raise typer.Exit(code=1)

    
    if branch is None:
        branch_result = subprocess.run(
            ["git", "-C", str(path), "branch", "--show-current"],
            capture_output=True,
            text=True
        )

        branch = branch_result.stdout.strip()

    if not branch:
        console.print("[red]Could not determine the current branch.[/red]")
        raise typer.Exit(code=1)

  
    result = subprocess.run(
        ["git", "-C", str(path), "push", "-u", "origin", branch],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        console.print(f"[red]Git error:[/red] {result.stderr.strip()}")
        raise typer.Exit(code=1)

    console.print(f"[green]✓ Successfully pushed {project} to origin/{branch}[/green]")
    if result.stderr.strip():
        console.print(result.stderr.strip())

@app.command("branch")
def branch_command(
    project:str = typer.Argument(...,help="Registered project name."),
    create:str | None = typer.Option(
        None,
        "--create",
        "-c",
        help="Create branch without switching."
    ),
    switch:str | None=typer.Option(
        None,
        "--switch",
        "-s",
        help="Switch between branches."
    ),
    delete:str | None=typer.Option(
        None,
        "--delete",
        help="Delete a branch."
    )
    
):
    path = get_project_path(project)
    
    if create:
        result = subprocess.run(
            ["git","-C",str(path),"branch",create],
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            console.print(f"[red]Git error:[/red] {result.stderr.strip()}")
            raise typer.Exit(code=1)

        console.print(f"[green]Created branch '{create}'.[/green]")
        return
    if switch:
            result = subprocess.run(
                ["git","-C",str(path),"switch",switch],
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                console.print(f"[red]Git error:[/red] {result.stderr.strip()}")
                raise typer.Exit(code=1)
    
            console.print(f"[green]Switched to   branch '{switch}'.[/green]")
            return
    
    if delete:
        result = subprocess.run(
            ["git","-C",str(path),"branch","-d",delete],
            capture_output=True,
            text=True
        )
        if result.returncode != 0:
            console.print(f"[red]Git error:[/red] {result.stderr.strip()}")
            raise typer.Exit(code=1)
            
        console.print(f"[green]Deleted branch '{delete}'.[/green]")
        return
    
    result = subprocess.run(
        ["git","-C",str(path),"branch"],
        capture_output=True,
        text=True
    )
    
    if result.returncode != 0:
        console.print(f"[red]Git error:[/red] {result.stderr.strip()}")
        raise typer.Exit(code=1)

    if not result.stdout.strip():
        console.print("[yellow]No branches found.[/yellow]")
        return

    console.print("[bold]Branches:[/bold]")
    console.print(result.stdout.strip())