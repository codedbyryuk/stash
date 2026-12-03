[![PyPI Downloads](https://static.pepy.tech/personalized-badge/stashkit?period=total&units=INTERNATIONAL_SYSTEM&left_color=BLACK&right_color=GREEN&left_text=downloads)](https://pepy.tech/projects/stashkit)

# About Stash

**Stash** is a Python CLI tool designed to eliminate boring and repetitive tasks. From organizing directories and finding duplicate files to automating project setups and managing Git repositories, Stash helps streamline your development workflow.

Stash is built with Python and is available on PyPI.

## Installation

Install Stash using pip:

```bash
pip install stashkit
```

Verify the installation:

```bash
stash --help
```

## Available Features

### `organize`

Organizes files in a directory into categories.

```bash
stash organize directory_name
```

### `rename`

Renames a file or folder.

```bash
stash rename file_name new_file_name
```

### `duplicates`

Finds duplicate files in a directory and lets you review and remove them.

```bash
stash duplicates directory_name
```

### `compress`

Compresses a file or folder into an archive.

```bash
stash compress directory_name
```

You can also specify a custom name for the compressed file:

```bash
stash compress directory_name -o new_name
```

### `find`

Finds files recursively by name or category.

Search by name:

```bash
stash find -n "file_name.txt"
```

Search by category, such as images, videos, or audio:

```bash
stash find -t image
```

### `automation`

Create, manage, and run reusable automation templates for project setup.

List available automations:

```bash
stash automation list
```

View an automation's details:

```bash
stash automation show python
```

Create a new automation:

```bash
stash automation create
```

Edit or delete an automation:

```bash
stash automation edit python
stash automation delete python
```

Run an automation to create a project:

```bash
stash automation run python my-project
```

Skip the confirmation prompt:

```bash
stash automation run python my-project --yes
```

Automations can create folders and files, execute commands, and open applications.

### Project Management

Stash can keep track of your projects, including projects created through its automation system.

**Register an existing project:**

```bash
stash register my-project "C:\path\to\project"
```

**List registered projects:**

```bash
stash projects
```

The project list displays registered paths and whether their directories are available.

**View project details:**

```bash
stash info my-project
```

Displays the project's path, availability, and the number of files and folders in its root directory.

**Open a project in VS Code:**

```bash
stash open my-project
```

**Open a project in File Explorer:**

```bash
stash open my-project --explorer
```

**Unregister a project:**

```bash
stash unregister my-project
```

Unregistering removes the project from Stash's registry without deleting its files.

### Git Integration

Stash includes Git commands for managing repositories directly from the terminal. You can initialize repositories, manage branches and remotes, commit changes, view history, and publish projects to remote repositories.

All Git commands use the name of a registered project.

**Check repository status:**

```bash
stash git status my-project
```

**Initialize a Git repository:**

```bash
stash git init my-project
```

**Stage project changes:**

```bash
stash git add my-project
```

**Commit changes:**

```bash
stash git commit my-project -m "Initial commit"
```

**Manage remotes:**

List configured remotes:

```bash
stash git remote my-project
```

Set a remote:

```bash
stash git remote my-project --set https://github.com/username/repository.git [NAME]
```

Remove a remote:

```bash
stash git remote my-project --remove [NAME]
```

**Push changes:**

```bash
stash git push my-project
```

Specify a branch:

```bash
stash git push my-project --branch main
```

**Manage branches:**

List branches:

```bash
stash git branch my-project
```

Create a branch:

```bash
stash git branch my-project --create feature-name
```

Switch branches:

```bash
stash git branch my-project --switch feature-name
```

Delete a branch:

```bash
stash git branch my-project --delete feature-name
```

**View commit history:**

```bash
stash git log my-project
```

Limit the number of displayed commits:

```bash
stash git log my-project --number 5
```

**Publish a project:**

```bash
stash git publish my-project
```

The interactive publishing workflow helps you connect an existing remote or create a new GitHub repository, review project changes, create a commit, and push your project.

## Tech Stack

- Python
- Typer — CLI commands and arguments
- Rich — terminal output and tables
- pathlib — filesystem paths
- shutil — file operations
- hashlib — file hashing
- zipfile — archive creation
- subprocess — executing commands and opening applications
- JSON — storing automation templates and the project registry

## Note

Stash is actively being developed. Features and commands may change in future releases.

## Links

- [PyPI Package](https://pypi.org/project/stashkit/)