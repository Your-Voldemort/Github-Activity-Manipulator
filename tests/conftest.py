"""Shared pytest fixtures for GitHub Activity Manipulator tests."""

import os
import shutil
import tempfile
from pathlib import Path
from typing import Generator

import pytest
from git import Repo


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Create a temporary directory for testing."""
    temp_path = Path(tempfile.mkdtemp())
    yield temp_path
    # Cleanup
    if temp_path.exists():
        shutil.rmtree(temp_path, ignore_errors=True)


@pytest.fixture
def temp_repo(temp_dir: Path) -> Generator[Repo, None, None]:
    """Create a temporary Git repository for testing."""
    repo = Repo.init(temp_dir)
    
    # Configure the repository
    with repo.config_writer() as config:
        config.set_value("user", "name", "Test User")
        config.set_value("user", "email", "test@example.com")
    
    # Create an initial commit
    readme_path = temp_dir / "README.md"
    readme_path.write_text("# Test Repository")
    repo.index.add(["README.md"])
    repo.index.commit("Initial commit")
    
    yield repo
    
    # Cleanup
    repo.close()


@pytest.fixture
def sample_config() -> dict:
    """Provide a sample configuration dictionary for testing."""
    return {
        "repository": {
            "path": "./test-repo",
            "remote_url": "https://github.com/test/repo.git",
            "author_name": "Test User",
            "author_email": "test@example.com",
        },
        "pattern": {
            "type": "linear",
            "start_date": "2024-01-01",
            "end_date": "2024-01-31",
            "min_commits_per_day": 1,
            "max_commits_per_day": 5,
        },
        "commit_message_template": "Activity update {date}",
    }
