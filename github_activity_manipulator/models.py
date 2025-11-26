"""Data models for GitHub Activity Manipulator."""

from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Dict, Optional, Any
import json
import yaml
from pathlib import Path


@dataclass
class CommitSpec:
    """Represents a single commit to be created.
    
    Attributes:
        timestamp: The datetime when the commit should be created
        message: The commit message
        file_changes: Dictionary mapping filenames to their content
        author_name: The name of the commit author
        author_email: The email of the commit author
    """
    timestamp: datetime
    message: str
    file_changes: Dict[str, str]
    author_name: str
    author_email: str
    
    def validate(self) -> None:
        """Validate the commit specification.
        
        Raises:
            ValueError: If any field is invalid
        """
        if not self.message or not self.message.strip():
            raise ValueError("Commit message cannot be empty")
        
        if not self.author_name or not self.author_name.strip():
            raise ValueError("Author name cannot be empty")
        
        if not self.author_email or not self.author_email.strip():
            raise ValueError("Author email cannot be empty")
        
        if "@" not in self.author_email:
            raise ValueError("Author email must be a valid email address")
        
        if not self.file_changes:
            raise ValueError("Commit must include at least one file change")


@dataclass
class PatternConfig:
    """Configuration for pattern generation.
    
    Attributes:
        pattern_type: Type of pattern ('linear', 'random', 'wave', 'custom')
        start_date: Start date for the pattern
        end_date: End date for the pattern
        min_commits_per_day: Minimum commits per day
        max_commits_per_day: Maximum commits per day
        custom_distribution: Optional custom distribution (date string -> count)
    """
    pattern_type: str
    start_date: datetime
    end_date: datetime
    min_commits_per_day: int = 1
    max_commits_per_day: int = 10
    custom_distribution: Optional[Dict[str, int]] = None
    
    def validate(self) -> None:
        """Validate the pattern configuration.
        
        Raises:
            ValueError: If any field is invalid
        """
        valid_types = ['linear', 'random', 'wave', 'custom']
        if self.pattern_type not in valid_types:
            raise ValueError(f"Pattern type must be one of {valid_types}")
        
        if self.start_date >= self.end_date:
            raise ValueError("Start date must be before end date")
        
        if self.min_commits_per_day < 0:
            raise ValueError("Minimum commits per day cannot be negative")
        
        if self.max_commits_per_day < self.min_commits_per_day:
            raise ValueError("Maximum commits per day must be >= minimum commits per day")
        
        if self.pattern_type == 'custom' and not self.custom_distribution:
            raise ValueError("Custom pattern type requires custom_distribution")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization.
        
        Returns:
            Dictionary representation of the pattern config
        """
        data = {
            'pattern_type': self.pattern_type,
            'start_date': self.start_date.isoformat(),
            'end_date': self.end_date.isoformat(),
            'min_commits_per_day': self.min_commits_per_day,
            'max_commits_per_day': self.max_commits_per_day,
        }
        if self.custom_distribution:
            data['custom_distribution'] = self.custom_distribution
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PatternConfig':
        """Create PatternConfig from dictionary.
        
        Args:
            data: Dictionary containing pattern configuration
            
        Returns:
            PatternConfig instance
        """
        return cls(
            pattern_type=data['pattern_type'],
            start_date=datetime.fromisoformat(data['start_date']) if isinstance(data['start_date'], str) else data['start_date'],
            end_date=datetime.fromisoformat(data['end_date']) if isinstance(data['end_date'], str) else data['end_date'],
            min_commits_per_day=data.get('min_commits_per_day', 1),
            max_commits_per_day=data.get('max_commits_per_day', 10),
            custom_distribution=data.get('custom_distribution'),
        )


@dataclass
class RepositoryConfig:
    """Repository configuration.
    
    Attributes:
        path: Path to the repository
        remote_url: Optional URL of the remote repository
        remote_name: Name of the remote (default: 'origin')
        branch: Branch name (default: 'main')
        author_name: Optional author name override
        author_email: Optional author email override
    """
    path: str
    remote_url: Optional[str] = None
    remote_name: str = 'origin'
    branch: str = 'main'
    author_name: Optional[str] = None
    author_email: Optional[str] = None
    
    def validate(self) -> None:
        """Validate the repository configuration.
        
        Raises:
            ValueError: If any field is invalid
        """
        if not self.path or not self.path.strip():
            raise ValueError("Repository path cannot be empty")
        
        if self.remote_url and not self.remote_url.strip():
            raise ValueError("Remote URL cannot be empty string")
        
        if not self.remote_name or not self.remote_name.strip():
            raise ValueError("Remote name cannot be empty")
        
        if not self.branch or not self.branch.strip():
            raise ValueError("Branch name cannot be empty")
        
        if self.author_name is not None and not self.author_name.strip():
            raise ValueError("Author name cannot be empty string")
        
        if self.author_email is not None and not self.author_email.strip():
            raise ValueError("Author email cannot be empty string")
        
        if self.author_email and "@" not in self.author_email:
            raise ValueError("Author email must be a valid email address")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization.
        
        Returns:
            Dictionary representation of the repository config
        """
        data = {
            'path': self.path,
            'remote_name': self.remote_name,
            'branch': self.branch,
        }
        if self.remote_url:
            data['remote_url'] = self.remote_url
        if self.author_name:
            data['author_name'] = self.author_name
        if self.author_email:
            data['author_email'] = self.author_email
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RepositoryConfig':
        """Create RepositoryConfig from dictionary.
        
        Args:
            data: Dictionary containing repository configuration
            
        Returns:
            RepositoryConfig instance
        """
        return cls(
            path=data['path'],
            remote_url=data.get('remote_url'),
            remote_name=data.get('remote_name', 'origin'),
            branch=data.get('branch', 'main'),
            author_name=data.get('author_name'),
            author_email=data.get('author_email'),
        )


@dataclass
class ApplicationConfig:
    """Complete application configuration.
    
    Attributes:
        repository: Repository configuration
        pattern: Pattern configuration
        file_template: Optional template for file content
        commit_message_template: Template for commit messages
        force_push: Whether to use force push
    """
    repository: RepositoryConfig
    pattern: PatternConfig
    file_template: Optional[str] = None
    commit_message_template: str = "Activity update {date}"
    force_push: bool = False
    
    def validate(self) -> None:
        """Validate the application configuration.
        
        Raises:
            ValueError: If any field is invalid
        """
        self.repository.validate()
        self.pattern.validate()
        
        if not self.commit_message_template or not self.commit_message_template.strip():
            raise ValueError("Commit message template cannot be empty")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization.
        
        Returns:
            Dictionary representation of the application config
        """
        data = {
            'repository': self.repository.to_dict(),
            'pattern': self.pattern.to_dict(),
            'commit_message_template': self.commit_message_template,
            'force_push': self.force_push,
        }
        if self.file_template:
            data['file_template'] = self.file_template
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ApplicationConfig':
        """Create ApplicationConfig from dictionary.
        
        Args:
            data: Dictionary containing application configuration
            
        Returns:
            ApplicationConfig instance
        """
        return cls(
            repository=RepositoryConfig.from_dict(data['repository']),
            pattern=PatternConfig.from_dict(data['pattern']),
            file_template=data.get('file_template'),
            commit_message_template=data.get('commit_message_template', "Activity update {date}"),
            force_push=data.get('force_push', False),
        )
    
    def to_json(self, file_path: Optional[str] = None) -> str:
        """Serialize to JSON.
        
        Args:
            file_path: Optional path to write JSON file
            
        Returns:
            JSON string representation
        """
        json_str = json.dumps(self.to_dict(), indent=2)
        
        if file_path:
            Path(file_path).write_text(json_str)
        
        return json_str
    
    @classmethod
    def from_json(cls, json_str: Optional[str] = None, file_path: Optional[str] = None) -> 'ApplicationConfig':
        """Deserialize from JSON.
        
        Args:
            json_str: JSON string to parse
            file_path: Path to JSON file to read
            
        Returns:
            ApplicationConfig instance
            
        Raises:
            ValueError: If neither json_str nor file_path is provided
        """
        if file_path:
            json_str = Path(file_path).read_text()
        elif json_str is None:
            raise ValueError("Either json_str or file_path must be provided")
        
        data = json.loads(json_str)
        return cls.from_dict(data)
    
    def to_yaml(self, file_path: Optional[str] = None) -> str:
        """Serialize to YAML.
        
        Args:
            file_path: Optional path to write YAML file
            
        Returns:
            YAML string representation
        """
        yaml_str = yaml.dump(self.to_dict(), default_flow_style=False, sort_keys=False)
        
        if file_path:
            Path(file_path).write_text(yaml_str)
        
        return yaml_str
    
    @classmethod
    def from_yaml(cls, yaml_str: Optional[str] = None, file_path: Optional[str] = None) -> 'ApplicationConfig':
        """Deserialize from YAML.
        
        Args:
            yaml_str: YAML string to parse
            file_path: Path to YAML file to read
            
        Returns:
            ApplicationConfig instance
            
        Raises:
            ValueError: If neither yaml_str nor file_path is provided
        """
        if file_path:
            yaml_str = Path(file_path).read_text()
        elif yaml_str is None:
            raise ValueError("Either yaml_str or file_path must be provided")
        
        data = yaml.safe_load(yaml_str)
        return cls.from_dict(data)
