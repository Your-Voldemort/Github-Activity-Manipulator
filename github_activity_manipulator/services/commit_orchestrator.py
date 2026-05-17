"""Orchestrate commit generation from patterns."""

import logging
from datetime import datetime, timezone
from typing import Dict, Optional

from github_activity_manipulator.generators import PatternGenerator
from github_activity_manipulator.models import ApplicationConfig, CommitSpec
from github_activity_manipulator.services import GitService
from github_activity_manipulator.utils import format_date

logger = logging.getLogger(__name__)


class CommitOrchestrator:
    """Orchestrate the generation of commits based on patterns."""
    
    def __init__(self, config: ApplicationConfig):
        """Initialize the commit orchestrator.
        
        Args:
            config: Application configuration
        """
        self.config = config
        self.config.validate()
        
        logger.info("Initializing CommitOrchestrator")
        logger.debug(f"Repository path: {config.repository.path}")
        logger.debug(f"Pattern type: {config.pattern.pattern_type}")
        
        self.git_service = GitService(self.config.repository.path)
        self.pattern_generator = PatternGenerator(self.config.pattern)
    
    def generate_commits(self, dry_run: bool = False) -> Dict[str, any]:
        """Generate commits according to the pattern.
        
        Args:
            dry_run: If True, don't actually create commits
            
        Returns:
            Dictionary with generation statistics
            
        Raises:
            Exception: If commit generation fails
        """
        logger.info(f"Starting commit generation (dry_run={dry_run})")
        
        # Generate the pattern distribution
        distribution = self.pattern_generator.generate()
        
        # Statistics
        stats = {
            'total_commits': 0,
            'days_with_commits': len(distribution),
            'date_range': (self.config.pattern.start_date, self.config.pattern.end_date),
            'commits_created': [],
        }
        
        total_planned = sum(distribution.values())
        logger.info(f"Planning to create {total_planned} commits across {len(distribution)} days")
        
        if dry_run:
            stats['total_commits'] = total_planned
            logger.info("Dry run completed - no commits created")
            return stats
        
        # Get author information
        author_name = self.config.repository.author_name
        author_email = self.config.repository.author_email
        
        logger.debug(f"Author: {author_name} <{author_email}>")
        
        # Generate commits for each day
        for date, num_commits in sorted(distribution.items()):
            logger.debug(f"Creating {num_commits} commit(s) for {date.date()}")
            
            for i in range(num_commits):
                # Create commit specification
                commit_date = self._create_commit_datetime(date, i, num_commits)
                message = self._generate_commit_message(commit_date, i + 1)
                file_changes = self._generate_file_changes(commit_date, i + 1)
                
                # Create the commit
                commit_sha = self.git_service.create_commit(
                    commit_date=commit_date,
                    message=message,
                    file_changes=file_changes,
                    author_name=author_name,
                    author_email=author_email,
                )
                
                stats['commits_created'].append({
                    'sha': commit_sha,
                    'date': commit_date,
                    'message': message,
                })
                stats['total_commits'] += 1
        
        logger.info(f"Successfully created {stats['total_commits']} commits")
        return stats
    
    def _create_commit_datetime(
        self,
        date: datetime,
        commit_index: int,
        total_commits: int
    ) -> datetime:
        """Create a datetime for a commit, spreading commits throughout the day.
        
        Args:
            date: Base date for the commit
            commit_index: Index of this commit (0-based)
            total_commits: Total commits for this day
            
        Returns:
            datetime with time component
        """
        # Spread commits throughout the day (8 AM to 8 PM)
        start_hour = 8
        end_hour = 20
        hours_range = end_hour - start_hour
        
        if total_commits == 1:
            hour = 12  # Noon for single commit
            minute = 0
        else:
            # Distribute commits evenly throughout the day
            fraction = commit_index / (total_commits - 1)
            total_minutes = hours_range * 60
            minutes_offset = int(fraction * total_minutes)
            hour = start_hour + (minutes_offset // 60)
            minute = minutes_offset % 60
        
        # Create datetime with timezone
        commit_datetime = datetime(
            date.year, date.month, date.day,
            hour, minute, 0,
            tzinfo=timezone.utc
        )
        
        return commit_datetime
    
    def _generate_commit_message(self, date: datetime, commit_number: int) -> str:
        """Generate a commit message from the template.
        
        Args:
            date: Commit date
            commit_number: Number of this commit for the day
            
        Returns:
            Formatted commit message
        """
        template = self.config.commit_message_template
        
        # Available template variables
        variables = {
            'date': format_date(date),
            'datetime': date.isoformat(),
            'commit_number': commit_number,
        }
        
        # Format the template
        try:
            message = template.format(**variables)
        except KeyError:
            # Fallback if template has invalid variables
            message = f"Activity update {format_date(date)}"
        
        return message
    
    def _generate_file_changes(
        self,
        date: datetime,
        commit_number: int
    ) -> Dict[str, str]:
        """Generate file changes for the commit.
        
        Args:
            date: Commit date
            commit_number: Number of this commit for the day
            
        Returns:
            Dictionary mapping filenames to content
        """
        # Generate file content from template or use default
        if self.config.file_template:
            template = self.config.file_template
            variables = {
                'date': format_date(date),
                'datetime': date.isoformat(),
                'commit_number': commit_number,
            }
            try:
                content = template.format(**variables)
            except KeyError:
                content = f"Activity log entry for {format_date(date)}\n"
        else:
            content = f"Activity log entry for {format_date(date)}\n"
            content += f"Commit #{commit_number}\n"
            content += f"Timestamp: {date.isoformat()}\n"
        
        # Use a timestamped filename to avoid conflicts
        filename = f"activity_{date.strftime('%Y%m%d_%H%M%S')}.txt"
        
        return {filename: content}
    
    def push_commits(self, force: bool = False) -> tuple[bool, str]:
        """Push commits to remote repository.
        
        Args:
            force: Whether to use force push
            
        Returns:
            Tuple of (success, message)
        """
        return self.git_service.push_commits(
            force=force or self.config.force_push,
            remote_name=self.config.repository.remote_name,
            branch=self.config.repository.branch,
        )
    
    def close(self) -> None:
        """Clean up resources."""
        self.git_service.close()
