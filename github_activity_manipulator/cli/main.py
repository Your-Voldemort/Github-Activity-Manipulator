"""Main CLI module for GitHub Activity Manipulator."""

import click
from rich.console import Console
from rich.table import Table
from pathlib import Path
from datetime import datetime

from github_activity_manipulator.config import ConfigManager
from github_activity_manipulator.generators import preview_pattern
from github_activity_manipulator.models import (
    ApplicationConfig,
    PatternConfig,
    RepositoryConfig,
)
from github_activity_manipulator.services import GitService, RepositoryError
from github_activity_manipulator.services.commit_orchestrator import CommitOrchestrator
from github_activity_manipulator.utils import parse_date, setup_logging

console = Console()


@click.group()
@click.version_option(version="0.1.0")
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose logging')
@click.option('--log-file', help='Path to log file')
@click.pass_context
def cli(ctx, verbose, log_file):
    """GitHub Activity Manipulator - Programmatically manage GitHub commit history."""
    # Initialize logging
    setup_logging(verbose=verbose, log_file=log_file)
    
    # Store in context for subcommands
    ctx.ensure_object(dict)
    ctx.obj['verbose'] = verbose
    ctx.obj['log_file'] = log_file


@cli.command()
@click.option('--path', default='./github-activity-repo', help='Path to initialize repository')
@click.option('--remote', help='Remote repository URL')
@click.option('--author-name', help='Git author name')
@click.option('--author-email', help='Git author email')
@click.option('--branch', default='main', help='Branch name')
def init(path, remote, author_name, author_email, branch):
    """Initialize a repository for activity manipulation."""
    try:
        console.print(f"[bold blue]Initializing repository at:[/bold blue] {path}")
        
        git_service = GitService(path)
        git_service.initialize_repository(
            remote_url=remote,
            user_name=author_name,
            user_email=author_email,
            branch=branch,
        )
        
        console.print("[bold green]✓[/bold green] Repository initialized successfully!")
        console.print(f"[dim]Path:[/dim] {path}")
        if remote:
            console.print(f"[dim]Remote:[/dim] {remote}")
        console.print(f"[dim]Branch:[/dim] {branch}")
        
    except RepositoryError as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise click.Abort()
    except Exception as e:
        console.print(f"[bold red]Unexpected error:[/bold red] {e}")
        raise click.Abort()


@cli.command()
@click.option('--config', 'config_file', help='Configuration file path')
@click.option('--path', help='Repository path')
@click.option('--start-date', help='Start date (YYYY-MM-DD)')
@click.option('--end-date', help='End date (YYYY-MM-DD)')
@click.option('--pattern', type=click.Choice(['linear', 'random', 'wave', 'custom']), 
              default='linear', help='Pattern type')
@click.option('--min-commits', type=int, default=1, help='Minimum commits per day')
@click.option('--max-commits', type=int, default=5, help='Maximum commits per day')
@click.option('--author-name', help='Git author name')
@click.option('--author-email', help='Git author email')
@click.option('--message-template', default='Activity update {date}', 
              help='Commit message template')
@click.option('--dry-run', is_flag=True, help='Preview without creating commits')
def generate(config_file, path, start_date, end_date, pattern, min_commits, max_commits,
             author_name, author_email, message_template, dry_run):
    """Generate commits based on a pattern."""
    try:
        # Load configuration
        if config_file:
            console.print(f"[bold blue]Loading configuration from:[/bold blue] {config_file}")
            config = ConfigManager.load_config(config_file)
        else:
            # Build configuration from CLI arguments
            if not path:
                console.print("[bold red]Error:[/bold red] --path is required when not using --config")
                raise click.Abort()
            
            if not start_date or not end_date:
                console.print("[bold red]Error:[/bold red] --start-date and --end-date are required")
                raise click.Abort()
            
            # Parse dates
            start = parse_date(start_date)
            end = parse_date(end_date)
            
            # Create configuration
            repo_config = RepositoryConfig(
                path=path,
                author_name=author_name,
                author_email=author_email,
            )
            
            pattern_config = PatternConfig(
                pattern_type=pattern,
                start_date=start,
                end_date=end,
                min_commits_per_day=min_commits,
                max_commits_per_day=max_commits,
            )
            
            config = ApplicationConfig(
                repository=repo_config,
                pattern=pattern_config,
                commit_message_template=message_template,
            )
        
        # Validate configuration
        config.validate()
        
        # Create orchestrator
        orchestrator = CommitOrchestrator(config)
        
        if dry_run:
            console.print("[bold yellow]DRY RUN MODE - No commits will be created[/bold yellow]")
        
        # Generate commits
        console.print(f"[bold blue]Generating commits with {pattern} pattern...[/bold blue]")
        stats = orchestrator.generate_commits(dry_run=dry_run)
        
        # Display results
        console.print(f"\n[bold green]✓[/bold green] Generation complete!")
        console.print(f"[dim]Total commits:[/dim] {stats['total_commits']}")
        console.print(f"[dim]Days with commits:[/dim] {stats['days_with_commits']}")
        console.print(f"[dim]Date range:[/dim] {stats['date_range'][0].date()} to {stats['date_range'][1].date()}")
        
        if not dry_run and stats['commits_created']:
            console.print(f"\n[dim]First commit:[/dim] {stats['commits_created'][0]['sha'][:8]}")
            console.print(f"[dim]Last commit:[/dim] {stats['commits_created'][-1]['sha'][:8]}")
        
        orchestrator.close()
        
    except RepositoryError as e:
        console.print(f"[bold red]Repository error:[/bold red] {e}")
        raise click.Abort()
    except ValueError as e:
        console.print(f"[bold red]Configuration error:[/bold red] {e}")
        raise click.Abort()
    except Exception as e:
        console.print(f"[bold red]Unexpected error:[/bold red] {e}")
        raise click.Abort()


@cli.command()
@click.option('--config', 'config_file', help='Configuration file path')
@click.option('--start-date', help='Start date (YYYY-MM-DD)')
@click.option('--end-date', help='End date (YYYY-MM-DD)')
@click.option('--pattern', type=click.Choice(['linear', 'random', 'wave']), 
              default='linear', help='Pattern type')
@click.option('--min-commits', type=int, default=1, help='Minimum commits per day')
@click.option('--max-commits', type=int, default=5, help='Maximum commits per day')
def preview(config_file, start_date, end_date, pattern, min_commits, max_commits):
    """Preview the commit pattern without creating commits."""
    try:
        # Load or create configuration
        if config_file:
            console.print(f"[bold blue]Loading configuration from:[/bold blue] {config_file}")
            config = ConfigManager.load_config(config_file)
            pattern_config = config.pattern
        else:
            if not start_date or not end_date:
                console.print("[bold red]Error:[/bold red] --start-date and --end-date are required")
                raise click.Abort()
            
            # Parse dates
            start = parse_date(start_date)
            end = parse_date(end_date)
            
            pattern_config = PatternConfig(
                pattern_type=pattern,
                start_date=start,
                end_date=end,
                min_commits_per_day=min_commits,
                max_commits_per_day=max_commits,
            )
        
        # Validate configuration
        pattern_config.validate()
        
        # Generate preview
        console.print(f"\n[bold blue]Pattern Preview[/bold blue]")
        preview_lines = preview_pattern(pattern_config, max_width=40)
        
        for line in preview_lines:
            console.print(line)
        
    except ValueError as e:
        console.print(f"[bold red]Configuration error:[/bold red] {e}")
        raise click.Abort()
    except Exception as e:
        console.print(f"[bold red]Unexpected error:[/bold red] {e}")
        raise click.Abort()


@cli.command()
@click.option('--path', help='Repository path')
@click.option('--config', 'config_file', help='Configuration file path')
@click.option('--force', is_flag=True, help='Force push to remote')
@click.option('--remote', default='origin', help='Remote name')
@click.option('--branch', help='Branch name')
def push(path, config_file, force, remote, branch):
    """Push commits to remote repository."""
    try:
        # Determine repository path
        if config_file:
            console.print(f"[bold blue]Loading configuration from:[/bold blue] {config_file}")
            config = ConfigManager.load_config(config_file)
            repo_path = config.repository.path
            remote = config.repository.remote_name
            branch = config.repository.branch
            force = force or config.force_push
        elif path:
            repo_path = path
        else:
            console.print("[bold red]Error:[/bold red] --path or --config is required")
            raise click.Abort()
        
        # Create Git service
        git_service = GitService(repo_path)
        
        # Validate repository
        is_valid, error = git_service.validate_repository()
        if not is_valid:
            console.print(f"[bold red]Repository validation failed:[/bold red] {error}")
            raise click.Abort()
        
        # Confirm force push
        if force:
            console.print("[bold yellow]⚠ WARNING: Force push will rewrite remote history[/bold yellow]")
            if not click.confirm("Are you sure you want to continue?"):
                console.print("Push cancelled.")
                return
        
        # Push commits
        console.print(f"[bold blue]Pushing commits to {remote}/{branch}...[/bold blue]")
        success, message = git_service.push_commits(
            force=force,
            remote_name=remote,
            branch=branch,
        )
        
        if success:
            console.print(f"[bold green]✓[/bold green] {message}")
        else:
            console.print(f"[bold red]✗[/bold red] {message}")
            
            # Provide helpful suggestions for common errors
            if "not found" in message.lower() and "remote" in message.lower():
                console.print("\n[bold yellow]💡 How to fix:[/bold yellow]")
                console.print("1. Create a repository on GitHub")
                console.print("2. Add the remote to your local repository:")
                console.print(f"   [cyan]cd {repo_path}[/cyan]")
                console.print(f"   [cyan]git remote add {remote} https://github.com/USERNAME/REPO.git[/cyan]")
                console.print("3. Try pushing again:")
                console.print(f"   [cyan]github-activity push --path {repo_path}[/cyan]")
            
            git_service.close()
            raise click.Abort()
        
        git_service.close()
        
    except RepositoryError as e:
        console.print(f"[bold red]Repository error:[/bold red] {e}")
        raise click.Abort()
    except click.Abort:
        # Re-raise click.Abort without additional message
        raise
    except Exception as e:
        console.print(f"[bold red]Unexpected error:[/bold red] {e}")
        raise click.Abort()


@cli.command()
@click.option('--path', required=True, help='Repository path')
def status(path):
    """Show status of a repository."""
    try:
        console.print(f"[bold blue]Repository Status[/bold blue]")
        console.print(f"[dim]Path:[/dim] {path}")
        console.print()
        
        # Create Git service
        git_service = GitService(path)
        
        # Check if repository exists
        if git_service.repo is None:
            console.print("[bold red]✗[/bold red] Not a Git repository")
            console.print("\n[dim]Run 'github-activity init --path {path}' to initialize[/dim]")
            raise click.Abort()
        
        # Validate repository
        is_valid, error = git_service.validate_repository()
        if is_valid:
            console.print("[bold green]✓[/bold green] Repository is valid")
        else:
            console.print(f"[bold yellow]⚠[/bold yellow] {error}")
        
        # Get commit count
        try:
            commit_count = git_service.get_commit_count()
            console.print(f"[dim]Total commits:[/dim] {commit_count}")
        except Exception:
            console.print("[dim]Total commits:[/dim] Unable to count")
        
        # Get current branch
        try:
            branch = git_service.repo.active_branch.name
            console.print(f"[dim]Current branch:[/dim] {branch}")
        except Exception:
            console.print("[dim]Current branch:[/dim] Unknown")
        
        # List remotes
        try:
            remotes = list(git_service.repo.remotes)
            if remotes:
                console.print(f"[dim]Remotes:[/dim]")
                for remote in remotes:
                    urls = list(remote.urls)
                    url_str = urls[0] if urls else "no URL"
                    console.print(f"  • {remote.name}: {url_str}")
            else:
                console.print("[dim]Remotes:[/dim] None configured")
        except Exception:
            console.print("[dim]Remotes:[/dim] Unable to list")
        
        # Get latest commit info
        try:
            if commit_count > 0:
                latest = git_service.repo.head.commit
                console.print(f"\n[bold]Latest Commit[/bold]")
                console.print(f"[dim]SHA:[/dim] {latest.hexsha[:8]}")
                console.print(f"[dim]Author:[/dim] {latest.author.name} <{latest.author.email}>")
                console.print(f"[dim]Date:[/dim] {latest.authored_datetime}")
                console.print(f"[dim]Message:[/dim] {latest.message.strip()[:60]}")
        except Exception:
            pass
        
        git_service.close()
        
    except RepositoryError as e:
        console.print(f"[bold red]Repository error:[/bold red] {e}")
        raise click.Abort()
    except click.Abort:
        raise
    except Exception as e:
        console.print(f"[bold red]Unexpected error:[/bold red] {e}")
        raise click.Abort()


if __name__ == "__main__":
    cli()
