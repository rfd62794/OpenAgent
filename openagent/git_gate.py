import subprocess
from pathlib import Path
import git
from rich.prompt import Confirm
from rich.console import Console

console = Console()

class GitGate:
    def __init__(self, repo_path: Path | str) -> None:
        self.repo_path = Path(repo_path)
        try:
            self.repo = git.Repo(self.repo_path)
        except git.InvalidGitRepositoryError:
            self.repo = None

    def has_changes(self) -> bool:
        if not self.repo: return False
        return self.repo.is_dirty(untracked_files=True)

    def get_diff_summary(self) -> str:
        if not self.repo: return ""
        changed_files = [item.a_path for item in self.repo.index.diff(None)]
        untracked = self.repo.untracked_files
        staged = [item.a_path for item in self.repo.index.diff("HEAD")]
        
        all_changed = list(set(changed_files + untracked + staged))
        if not all_changed:
            return "No files changed."
        
        files_str = ", ".join(all_changed)
        return f"{len(all_changed)} files changed: {files_str}"

    def commit(self, message: str, confirm_fn=None) -> bool:
        if confirm_fn is None:
            confirm_fn = lambda prompt_text: Confirm.ask(prompt_text)
            
        if not self.repo:
            console.print("[dim]Not a git repository. Skipping commit.[/dim]")
            return False
            
        if not self.has_changes():
            console.print("[dim]No changes to commit.[/dim]")
            return False

        summary = self.get_diff_summary()
        console.print(f"[cyan]Git Diff Summary:[/cyan] {summary}")
        
        if not confirm_fn("[bold]Commit these changes?[/bold]"):
            console.print("[yellow]Commit declined by architect.[/yellow]")
            return False
            
        # Subprocess for write ops
        try:
            subprocess.run(["git", "add", "-A"], cwd=self.repo_path, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", message], cwd=self.repo_path, check=True, capture_output=True)
            console.print("[green]Committed successfully.[/green]")
            return True
        except subprocess.CalledProcessError as e:
            console.print(f"[red]Commit failed: {e.stderr.decode('utf-8')}[/red]")
            return False

    def push(self, confirm_fn=None) -> bool:
        if confirm_fn is None:
            confirm_fn = lambda prompt_text: Confirm.ask(prompt_text)
            
        if not self.repo: return False
        
        try:
            branch = self.repo.active_branch.name
        except TypeError:
            branch = "HEAD" # Dev in detached head
            
        try:
            remote = self.repo.remotes[0].name
        except IndexError:
            remote = "origin"

        if not confirm_fn(f"[bold]Push to {remote}/{branch}?[/bold]"):
            console.print("[yellow]Push declined by architect.[/yellow]")
            return False
            
        try:
            subprocess.run(["git", "push"], cwd=self.repo_path, check=True, capture_output=True)
            console.print(f"[green]Pushed to {remote}/{branch} successfully.[/green]")
            return True
        except subprocess.CalledProcessError as e:
            console.print(f"[red]Push failed: {e.stderr.decode('utf-8')}[/red]")
            return False
