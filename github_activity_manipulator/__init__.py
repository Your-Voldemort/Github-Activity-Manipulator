"""GitHub Activity Manipulator - A tool for programmatically managing GitHub commit history.

This package provides tools to:
- Create commits with custom timestamps (backdated commits)
- Generate activity patterns (linear, random, wave, custom)
- Manage GitHub contribution graph appearance
- Save and load configurations from YAML/JSON files

Quick Start:
    >>> from github_activity_manipulator import (
    ...     ApplicationConfig, PatternConfig, RepositoryConfig,
    ...     PatternGenerator, GitService, CommitOrchestrator
    ... )
    >>> from datetime import datetime
    >>> 
    >>> # Configure pattern
    >>> pattern = PatternConfig(
    ...     pattern_type='wave',
    ...     start_date=datetime(2024, 1, 1),
    ...     end_date=datetime(2024, 1, 31),
    ...     min_commits_per_day=1,
    ...     max_commits_per_day=5,
    ... )
    >>> 
    >>> # Generate preview
    >>> generator = PatternGenerator(pattern)
    >>> distribution = generator.generate()
"""

__version__ = "0.1.0"
__author__ = "GitHub Activity Manipulator Contributors"
__license__ = "MIT"

# Core models
from github_activity_manipulator.models import (
    CommitSpec,
    PatternConfig,
    RepositoryConfig,
    ApplicationConfig,
)

# Services
from github_activity_manipulator.services import GitService, RepositoryError
from github_activity_manipulator.services.commit_orchestrator import CommitOrchestrator

# Generators
from github_activity_manipulator.generators import PatternGenerator, preview_pattern

# Configuration
from github_activity_manipulator.config import ConfigManager

# Utilities
from github_activity_manipulator.utils import (
    parse_date,
    format_date,
    format_datetime,
)

__all__ = [
    # Version info
    '__version__',
    '__author__',
    '__license__',
    # Models
    'CommitSpec',
    'PatternConfig',
    'RepositoryConfig',
    'ApplicationConfig',
    # Services
    'GitService',
    'RepositoryError',
    'CommitOrchestrator',
    # Generators
    'PatternGenerator',
    'preview_pattern',
    # Configuration
    'ConfigManager',
    # Utilities
    'parse_date',
    'format_date',
    'format_datetime',
]
