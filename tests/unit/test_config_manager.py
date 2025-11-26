"""Unit tests for configuration manager."""

import tempfile
from pathlib import Path
from datetime import datetime

import pytest

from github_activity_manipulator.config import ConfigManager
from github_activity_manipulator.models import (
    ApplicationConfig,
    PatternConfig,
    RepositoryConfig,
)


class TestConfigManager:
    """Test the ConfigManager class."""
    
    def test_load_yaml_config(self, tmp_path):
        """Test loading configuration from YAML file."""
        # Create a sample YAML config
        config_content = """
repository:
  path: ./test-repo
  remote_url: https://github.com/user/repo.git
  author_name: Test User
  author_email: test@example.com
pattern:
  pattern_type: linear
  start_date: '2024-01-01T00:00:00'
  end_date: '2024-01-31T00:00:00'
  min_commits_per_day: 1
  max_commits_per_day: 5
commit_message_template: 'Activity {date}'
"""
        
        config_file = tmp_path / "config.yaml"
        config_file.write_text(config_content)
        
        # Load configuration
        config = ConfigManager.load_config(str(config_file))
        
        # Verify
        assert config.repository.path == './test-repo'
        assert config.repository.remote_url == 'https://github.com/user/repo.git'
        assert config.pattern.pattern_type == 'linear'
        assert config.pattern.min_commits_per_day == 1
        assert config.pattern.max_commits_per_day == 5
    
    def test_load_json_config(self, tmp_path):
        """Test loading configuration from JSON file."""
        # Create a sample JSON config
        config_content = """{
  "repository": {
    "path": "./test-repo",
    "remote_url": "https://github.com/user/repo.git"
  },
  "pattern": {
    "pattern_type": "random",
    "start_date": "2024-01-01T00:00:00",
    "end_date": "2024-01-31T00:00:00",
    "min_commits_per_day": 2,
    "max_commits_per_day": 8
  },
  "commit_message_template": "Update {date}"
}"""
        
        config_file = tmp_path / "config.json"
        config_file.write_text(config_content)
        
        # Load configuration
        config = ConfigManager.load_config(str(config_file))
        
        # Verify
        assert config.repository.path == './test-repo'
        assert config.pattern.pattern_type == 'random'
        assert config.pattern.min_commits_per_day == 2
    
    def test_load_nonexistent_file(self):
        """Test loading from non-existent file raises error."""
        with pytest.raises(FileNotFoundError):
            ConfigManager.load_config("nonexistent.yaml")
    
    def test_load_unsupported_format(self, tmp_path):
        """Test loading unsupported file format raises error."""
        config_file = tmp_path / "config.txt"
        config_file.write_text("some content")
        
        with pytest.raises(ValueError, match="Unsupported configuration file format"):
            ConfigManager.load_config(str(config_file))
    
    def test_save_yaml_config(self, tmp_path):
        """Test saving configuration to YAML file."""
        config = ApplicationConfig(
            repository=RepositoryConfig(path='./test-repo'),
            pattern=PatternConfig(
                pattern_type='linear',
                start_date=datetime(2024, 1, 1),
                end_date=datetime(2024, 1, 31),
            ),
        )
        
        config_file = tmp_path / "config.yaml"
        ConfigManager.save_config(config, str(config_file))
        
        # Verify file was created
        assert config_file.exists()
        
        # Load it back and verify
        loaded_config = ConfigManager.load_config(str(config_file))
        assert loaded_config.repository.path == './test-repo'
        assert loaded_config.pattern.pattern_type == 'linear'
    
    def test_save_json_config(self, tmp_path):
        """Test saving configuration to JSON file."""
        config = ApplicationConfig(
            repository=RepositoryConfig(path='./test-repo'),
            pattern=PatternConfig(
                pattern_type='random',
                start_date=datetime(2024, 1, 1),
                end_date=datetime(2024, 1, 31),
            ),
        )
        
        config_file = tmp_path / "config.json"
        ConfigManager.save_config(config, str(config_file))
        
        # Verify file was created
        assert config_file.exists()
        
        # Load it back and verify
        loaded_config = ConfigManager.load_config(str(config_file))
        assert loaded_config.repository.path == './test-repo'
        assert loaded_config.pattern.pattern_type == 'random'
    
    def test_create_default_config(self):
        """Test creating default configuration."""
        config = ConfigManager.create_default_config(
            repo_path='./my-repo',
            remote_url='https://github.com/user/repo.git',
            pattern_type='wave',
        )
        
        # Verify defaults
        assert config.repository.path == './my-repo'
        assert config.repository.remote_url == 'https://github.com/user/repo.git'
        assert config.pattern.pattern_type == 'wave'
        assert config.pattern.min_commits_per_day == 1
        assert config.pattern.max_commits_per_day == 5
        
        # Verify date range is approximately 30 days
        date_diff = (config.pattern.end_date - config.pattern.start_date).days
        assert date_diff >= 29 and date_diff <= 31
