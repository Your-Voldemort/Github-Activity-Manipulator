"""Git service for repository operations."""

import os
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional, Tuple

from git import Repo, GitCommandError, InvalidGitRepositoryError, Actor
from git.exc import NoSuchPathError

logger = logging.getLogger(__name__)


class RepositoryError(Exception):
    """Exception raised for repository operation errors."""
    pass


class GitService:
    """Service for managing Git repository operations.
    
    This service handles repository initialization, commit creation with
    custom timestamps, and pushing commits to remote repositories.
    """
    
    def __init__(self, repo_path: str):
        """Initialize the Git service.
        
        Args:
            repo_path: Path to the Git repository
        """
        self.repo_path = Path(repo_path)
        self.repo: Optional[Repo] = None
        
        logger.debug(f"Initializing GitService for path: {self.repo_path}")
        
        # Try to open existing repository
        if self.repo_path.exists():
            try:
                self.repo = Repo(self.repo_path)
                logger.info(f"Opened existing repository at {self.repo_path}")
            except InvalidGitRepositoryError:
                # Path exists but is not a Git repository
                logger.debug(f"Path exists but is not a Git repository: {self.repo_path}")
                pass
    
    def initialize_repository(
        self,
        remote_url: Optional[str] = None,
        user_name: Optional[str] = None,
        user_email: Optional[str] = None,
        branch: str = 'main'
    ) -> None:
        """Initialize a new Git repository.
        
        Args:
            remote_url: Optional URL of the remote repository
            user_name: Optional Git user name
            user_email: Optional Git user email
            branch: Branch name (default: 'main')
            
        Raises:
            RepositoryError: If repository already exists or initialization fails
        """
        logger.info(f"Initializing repository at {self.repo_path}")
        logger.debug(f"Remote URL: {remote_url}, User: {user_name}, Email: {user_email}, Branch: {branch}")
        
        # Check if repository already exists
        if self.repo is not None:
            logger.error(f"Repository already exists at {self.repo_path}")
            raise RepositoryError(f"Repository already exists at {self.repo_path}")
        
        if self.repo_path.exists() and any(self.repo_path.iterdir()):
            # Check if it's a git repo
            try:
                Repo(self.repo_path)
                logger.error(f"Repository already exists at {self.repo_path}")
                raise RepositoryError(f"Repository already exists at {self.repo_path}")
            except InvalidGitRepositoryError:
                # Not a git repo, but directory is not empty
                logger.error(f"Directory {self.repo_path} is not empty")
                raise RepositoryError(f"Directory {self.repo_path} is not empty")
        
        try:
            # Create directory if it doesn't exist
            logger.debug(f"Creating directory: {self.repo_path}")
            self.repo_path.mkdir(parents=True, exist_ok=True)
            
            # Initialize repository
            logger.debug("Initializing Git repository")
            self.repo = Repo.init(self.repo_path)
            
            # Configure user if provided
            if user_name or user_email:
                logger.debug(f"Configuring Git user: {user_name} <{user_email}>")
                with self.repo.config_writer() as config:
                    if user_name:
                        config.set_value("user", "name", user_name)
                    if user_email:
                        config.set_value("user", "email", user_email)
            
            # Add remote if provided
            if remote_url:
                logger.info(f"Adding remote 'origin': {remote_url}")
                self.repo.create_remote('origin', remote_url)
            
            # Create initial commit on the specified branch
            logger.debug("Creating initial commit")
            readme_path = self.repo_path / "README.md"
            readme_path.write_text("# GitHub Activity Repository\n\nInitialized by GitHub Activity Manipulator\n")
            self.repo.index.add(["README.md"])
            self.repo.index.commit("Initial commit")
            
            # Rename branch if not already the target branch
            if self.repo.active_branch.name != branch:
                logger.debug(f"Renaming branch to '{branch}'")
                self.repo.active_branch.rename(branch)
            
            logger.info(f"Repository initialized successfully at {self.repo_path}")
                
        except Exception as e:
            logger.error(f"Failed to initialize repository: {str(e)}", exc_info=True)
            # Cleanup on failure
            if self.repo_path.exists():
                import shutil
                shutil.rmtree(self.repo_path, ignore_errors=True)
            self.repo = None
            raise RepositoryError(f"Failed to initialize repository: {str(e)}")
    
    def validate_repository(self) -> Tuple[bool, Optional[str]]:
        """Validate that the repository is properly configured.
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if self.repo is None:
            return False, "Repository not initialized"
        
        try:
            # Check if we can access the repository
            _ = self.repo.git_dir
            
            # Check if user is configured
            try:
                with self.repo.config_reader() as config:
                    user_name = config.get_value("user", "name", default=None)
                    user_email = config.get_value("user", "email", default=None)
                    
                    if not user_name:
                        return False, "Git user name not configured"
                    if not user_email:
                        return False, "Git user email not configured"
            except Exception:
                return False, "Unable to read Git configuration"
            
            return True, None
            
        except Exception as e:
            return False, f"Repository validation failed: {str(e)}"
    
    def create_commit(
        self,
        commit_date: datetime,
        message: str,
        file_changes: Dict[str, str],
        author_name: Optional[str] = None,
        author_email: Optional[str] = None
    ) -> str:
        """Create a commit with a specific timestamp.
        
        Args:
            commit_date: The datetime for the commit
            message: Commit message
            file_changes: Dictionary mapping filenames to their content
            author_name: Optional author name (uses repo config if not provided)
            author_email: Optional author email (uses repo config if not provided)
            
        Returns:
            The commit SHA
            
        Raises:
            RepositoryError: If repository is not initialized or commit fails
        """
        if self.repo is None:
            logger.error("Attempted to create commit on uninitialized repository")
            raise RepositoryError("Repository not initialized")
        
        if not message or not message.strip():
            logger.error("Attempted to create commit with empty message")
            raise RepositoryError("Commit message cannot be empty")
        
        if not file_changes:
            logger.error("Attempted to create commit without file changes")
            raise RepositoryError("At least one file change is required")
        
        logger.debug(f"Creating commit: {message[:50]}... with {len(file_changes)} file(s)")
        
        try:
            # Get author information
            if author_name is None or author_email is None:
                with self.repo.config_reader() as config:
                    if author_name is None:
                        author_name = config.get_value("user", "name", default="Unknown")
                    if author_email is None:
                        author_email = config.get_value("user", "email", default="unknown@example.com")
            
            logger.debug(f"Author: {author_name} <{author_email}>")
            
            # Create or modify files
            files_to_add = []
            for filename, content in file_changes.items():
                file_path = self.repo_path / filename
                file_path.parent.mkdir(parents=True, exist_ok=True)
                file_path.write_text(content)
                files_to_add.append(filename)
                logger.debug(f"Modified file: {filename}")
            
            # Stage files
            self.repo.index.add(files_to_add)
            logger.debug(f"Staged {len(files_to_add)} file(s)")
            
            # Create commit with custom timestamp
            # GitPython uses Actor for author/committer
            author = Actor(author_name, author_email)
            
            # GitPython expects datetime objects with timezone info
            # Ensure commit_date has timezone info
            if commit_date.tzinfo is None:
                from datetime import timezone
                commit_date = commit_date.replace(tzinfo=timezone.utc)
            
            # Create the commit with both author_date and commit_date set
            commit = self.repo.index.commit(
                message,
                author=author,
                committer=author,
                author_date=commit_date,
                commit_date=commit_date
            )
            
            logger.info(f"Created commit {commit.hexsha[:8]} at {commit_date}")
            
            return commit.hexsha
            
        except GitCommandError as e:
            logger.error(f"Git command failed: {str(e)}", exc_info=True)
            raise RepositoryError(f"Git command failed: {str(e)}")
        except Exception as e:
            logger.error(f"Failed to create commit: {str(e)}", exc_info=True)
            raise RepositoryError(f"Failed to create commit: {str(e)}")
    
    def push_commits(
        self,
        force: bool = False,
        remote_name: str = 'origin',
        branch: Optional[str] = None
    ) -> Tuple[bool, str]:
        """Push commits to remote repository.
        
        Args:
            force: Whether to use force push
            remote_name: Name of the remote (default: 'origin')
            branch: Branch name (uses current branch if not specified)
            
        Returns:
            Tuple of (success, message)
            
        Raises:
            RepositoryError: If repository is not initialized
        """
        if self.repo is None:
            logger.error("Attempted to push commits on uninitialized repository")
            raise RepositoryError("Repository not initialized")
        
        logger.info(f"Pushing commits to {remote_name}/{branch or 'current branch'} (force={force})")
        
        try:
            # Get the remote
            if remote_name not in [remote.name for remote in self.repo.remotes]:
                # Provide helpful error message
                if len(list(self.repo.remotes)) == 0:
                    logger.warning(f"Remote '{remote_name}' not found. No remotes configured.")
                    return False, (
                        f"Remote '{remote_name}' not found. No remotes configured.\n"
                        f"Add a remote with: cd {self.repo_path} && git remote add {remote_name} <URL>"
                    )
                else:
                    available = ', '.join([r.name for r in self.repo.remotes])
                    logger.warning(f"Remote '{remote_name}' not found. Available: {available}")
                    return False, f"Remote '{remote_name}' not found. Available remotes: {available}"
            
            remote = self.repo.remote(remote_name)
            
            # Get branch name
            if branch is None:
                branch = self.repo.active_branch.name
            
            logger.debug(f"Target branch: {branch}")
            
            # Count commits to push
            try:
                # Get commits that would be pushed
                commits_to_push = list(self.repo.iter_commits(f'{remote_name}/{branch}..{branch}'))
                commit_count = len(commits_to_push)
                logger.debug(f"Commits to push: {commit_count}")
            except GitCommandError:
                # Remote branch doesn't exist yet, count all commits
                commit_count = len(list(self.repo.iter_commits(branch)))
                logger.debug(f"Remote branch doesn't exist. Total commits: {commit_count}")
            
            # Push with or without force
            push_args = [f'{branch}:{branch}']
            if force:
                push_args.insert(0, '--force')
                logger.warning("Using force push - this will rewrite remote history")
            
            logger.debug(f"Executing push with args: {push_args}")
            push_info = remote.push(push_args)
            
            # Check if push was successful
            if push_info and push_info[0].flags & push_info[0].ERROR:
                error_msg = push_info[0].summary if push_info else "Unknown error"
                logger.error(f"Push failed: {error_msg}")
                return False, f"Push failed: {error_msg}"
            
            logger.info(f"Successfully pushed {commit_count} commit(s)")
            return True, f"Successfully pushed {commit_count} commit(s)"
            
        except GitCommandError as e:
            # Parse error message for common issues
            error_str = str(e)
            logger.error(f"Git command failed during push: {error_str}", exc_info=True)
            
            if "authentication" in error_str.lower() or "permission" in error_str.lower():
                return False, f"Authentication failed: Check your credentials or access token"
            elif "network" in error_str.lower() or "connection" in error_str.lower():
                return False, f"Network error: Check your internet connection"
            else:
                return False, f"Push failed: {error_str}"
        except Exception as e:
            logger.error(f"Unexpected error during push: {str(e)}", exc_info=True)
            return False, f"Push failed: {str(e)}"
    
    def get_commit_count(self) -> int:
        """Get the total number of commits in the repository.
        
        Returns:
            Number of commits
            
        Raises:
            RepositoryError: If repository is not initialized
        """
        if self.repo is None:
            raise RepositoryError("Repository not initialized")
        
        try:
            return len(list(self.repo.iter_commits()))
        except Exception as e:
            raise RepositoryError(f"Failed to count commits: {str(e)}")
    
    def close(self) -> None:
        """Close the repository connection."""
        if self.repo is not None:
            self.repo.close()
            self.repo = None
