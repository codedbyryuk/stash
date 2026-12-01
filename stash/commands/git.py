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
    remote_name:str = typer.Argument("origin"),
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
            ["git","-C",str(path),"remote","remove",remote_name],
            capture_output = True,
            text=True
        )
    elif remote_url:
        result = subprocess.run(
            ["git","-C",str(path),"get-url",remote_name],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            command = ["git", "-C", str(path), "remote", "set-url",remote_name, remote_url]
        else:
            command = ["git", "-C", str(path), "remote", "add", remote_name, remote_url]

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
    
@app.command("log")
def log_command(
    project:str=typer.Argument(...,help="Registered project name."),
    log_number:str | None=typer.Option(
        None,
        "--number",
        "-n",
        help="Limits the output to the last n commits."
    )
):
    path= get_project_path(project)
    if log_number:
        result = subprocess.run(
            ["git","-C",str(path),"log","-n",log_number],
            capture_output=True,
            text=True
        )
        if result.returncode != 0:
                    console.print(f"[red]Git error:[/red] {result.stderr.strip()}")
                    raise typer.Exit(code=1)
                
        console.print(result.stdout.strip())
        return
    
    result = subprocess.run(
        ["git","-C",str(path),"log"],
        capture_output=True,
        text=True
    )
    
    if result.returncode != 0:
            console.print(f"[red]Git error:[/red] {result.stderr.strip()}")
            raise typer.Exit(code=1)
        
    console.print(result.stdout.strip())
    
@app.command("publish")
def publish_command(
    project:str = typer.Argument(...,help="Registered project name.")
):
    path = get_project_path(project)
    
    result = subprocess.run(
        ["git", "-C", str(path), "rev-parse", "--is-inside-work-tree"],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        console.print("[yellow]Git is not initialized for this project.[/yellow]")
        return

    console.print(f"[green]Project '{project}' is ready for publishing.[/green]")
    
    
    remote_result = subprocess.run(
    ["git", "-C", str(path), "remote"],
    capture_output=True,
    text=True
    )

    if remote_result.returncode != 0:
        console.print(f"[red]Git error:[/red] {remote_result.stderr.strip()}")
        raise typer.Exit(code=1)

    remotes = remote_result.stdout.strip().splitlines()

    if remotes:
        console.print("[bold]Available remotes:[/bold]")

        for i, remote in enumerate(remotes, start=1):
            console.print(f"{i}. {remote}")

        selected = typer.prompt(
            "Enter the remote name you want to publish to",
            type=str
        )

        if selected not in remotes:
            console.print("[red]Invalid remote name.[/red]")
            raise typer.Exit(code=1)

        console.print(f"[green]Using remote '{selected}'.[/green]")

    else:
        console.print("[yellow]No remotes configured.[/yellow]")

        choice = typer.prompt(
            "Choose (1: Connect existing repository, 2: Create new GitHub repository)",
            type=int
        )

        if choice == 1:
            console.print("Let's connect an existing repository.")
            remote_url = typer.prompt("Enter the repository url")
            remote_name = typer.prompt("Enter the remote name (default: origin)",default="origin")
            result = subprocess.run(
                ["git", "-C", str(path), "remote", "add", remote_name, remote_url],
                capture_output=True,
                text=True
            )

            if result.returncode != 0:
                console.print(f"[red]Git error:[/red] {result.stderr.strip()}")
                raise typer.Exit(code=1)

            console.print("[green]Repository connected successfully![/green]")
        elif choice == 2:
            console.print("[bold]Create a GitHub repository[/bold]")

            repo_name = typer.prompt("Repository name")

            visibility = typer.prompt(
                "Repository visibility (public/private)",
                default="public"
            ).lower()

            if visibility not in ("public", "private"):
                console.print("[red]Invalid visibility.[/red]")
                raise typer.Exit(code=1)

            remote_name = typer.prompt("Remote name", default="origin")

            result = subprocess.run(
                [
                    "gh", "repo", "create", repo_name,
                    f"--{visibility}",
                    "--source", str(path),
                    "--remote", remote_name
                ],
                capture_output=True,
                text=True
            )

            if result.returncode != 0:
                console.print(f"[red]GitHub CLI error:[/red] {result.stderr.strip()}")
                raise typer.Exit(code=1)

            console.print(f"[green]GitHub repository '{repo_name}' created and connected![/green]")
        else:
            console.print("[red]Invalid choice.[/red]")
            raise typer.Exit(code=1)