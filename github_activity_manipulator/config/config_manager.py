"""Configuration management for GitHub Activity Manipulator."""

from pathlib import Path
from typing import Optional

from github_activity_manipulator.models import ApplicationConfig


class ConfigManager:
    """Manage application configuration loading and saving."""
    
    @staticmethod
    def load_config(file_path: str) -> ApplicationConfig:
        """Load configuration from a file.
        
        Args:
            file_path: Path to the configuration file
            
        Returns:
            ApplicationConfig instance
            
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file format is invalid
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Configuration file not found: {file_path}")
        
        # Determine format from extension
        suffix = path.suffix.lower()
        
        if suffix in ['.yaml', '.yml']:
            return ApplicationConfig.from_yaml(file_path=file_path)
        elif suffix == '.json':
            return ApplicationConfig.from_json(file_path=file_path)
        else:
            raise ValueError(f"Unsupported configuration file format: {suffix}")
    
    @staticmethod
    def save_config(config: ApplicationConfig, file_path: str) -> None:
        """Save configuration to a file.
        
        Args:
            config: Configuration to save
            file_path: Path to save the configuration
            
        Raises:
            ValueError: If file format is invalid
        """
        # Validate configuration before saving
        config.validate()
        
        path = Path(file_path)
        
        # Determine format from extension
        suffix = path.suffix.lower()
        
        if suffix in ['.yaml', '.yml']:
            config.to_yaml(file_path=file_path)
        elif suffix == '.json':
            config.to_json(file_path=file_path)
        else:
            raise ValueError(f"Unsupported configuration file format: {suffix}")
    
    @staticmethod
    def create_default_config(
        repo_path: str,
        remote_url: Optional[str] = None,
        pattern_type: str = 'linear'
    ) -> ApplicationConfig:
        """Create a default configuration.
        
        Args:
            repo_path: Path to the repository
            remote_url: Optional remote URL
            pattern_type: Type of pattern to use
            
        Returns:
            ApplicationConfig with default values
        """
        from datetime import datetime, timedelta
        
        from github_activity_manipulator.models import (
            PatternConfig,
            RepositoryConfig,
        )
        
        # Default date range: last 30 days
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        repo_config = RepositoryConfig(
            path=repo_path,
            remote_url=remote_url,
        )
        
        pattern_config = PatternConfig(
            pattern_type=pattern_type,
            start_date=start_date,
            end_date=end_date,
            min_commits_per_day=1,
            max_commits_per_day=5,
        )
        
        return ApplicationConfig(
            repository=repo_config,
            pattern=pattern_config,
        )
