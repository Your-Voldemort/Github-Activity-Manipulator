"""Unit tests for CLI commands."""

import pytest
from click.testing import CliRunner

from github_activity_manipulator.cli.main import cli


class TestCLI:
    """Test the CLI commands."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.runner = CliRunner()
    
    def test_cli_version(self):
        """Test version option shows version."""
        result = self.runner.invoke(cli, ['--version'])
        assert result.exit_code == 0
        assert '0.1.0' in result.output
    
    def test_cli_help(self):
        """Test help shows available commands."""
        result = self.runner.invoke(cli, ['--help'])
        assert result.exit_code == 0
        assert 'generate' in result.output
        assert 'init' in result.output
        assert 'preview' in result.output
        assert 'push' in result.output
    
    def test_init_help(self):
        """Test init command help."""
        result = self.runner.invoke(cli, ['init', '--help'])
        assert result.exit_code == 0
        assert '--path' in result.output
        assert '--remote' in result.output
        assert '--author-name' in result.output
        assert '--author-email' in result.output
    
    def test_generate_help(self):
        """Test generate command help."""
        result = self.runner.invoke(cli, ['generate', '--help'])
        assert result.exit_code == 0
        assert '--config' in result.output
        assert '--start-date' in result.output
        assert '--end-date' in result.output
        assert '--pattern' in result.output
        assert '--dry-run' in result.output
    
    def test_preview_help(self):
        """Test preview command help."""
        result = self.runner.invoke(cli, ['preview', '--help'])
        assert result.exit_code == 0
        assert '--start-date' in result.output
        assert '--end-date' in result.output
        assert '--pattern' in result.output
    
    def test_push_help(self):
        """Test push command help."""
        result = self.runner.invoke(cli, ['push', '--help'])
        assert result.exit_code == 0
        assert '--path' in result.output
        assert '--force' in result.output
        assert '--remote' in result.output
    
    def test_preview_linear_pattern(self):
        """Test preview command with linear pattern."""
        result = self.runner.invoke(cli, [
            'preview',
            '--start-date', '2024-01-01',
            '--end-date', '2024-01-07',
            '--pattern', 'linear',
            '--min-commits', '2',
            '--max-commits', '4',
        ])
        assert result.exit_code == 0
        assert 'Pattern: linear' in result.output
        assert '2024-01-01' in result.output
    
    def test_preview_wave_pattern(self):
        """Test preview command with wave pattern."""
        result = self.runner.invoke(cli, [
            'preview',
            '--start-date', '2024-01-01',
            '--end-date', '2024-01-14',
            '--pattern', 'wave',
        ])
        assert result.exit_code == 0
        assert 'Pattern: wave' in result.output
    
    def test_preview_random_pattern(self):
        """Test preview command with random pattern."""
        result = self.runner.invoke(cli, [
            'preview',
            '--start-date', '2024-01-01',
            '--end-date', '2024-01-10',
            '--pattern', 'random',
        ])
        assert result.exit_code == 0
        assert 'Pattern: random' in result.output
    
    def test_preview_missing_dates(self):
        """Test preview command fails without dates."""
        result = self.runner.invoke(cli, ['preview', '--pattern', 'linear'])
        assert result.exit_code != 0
        assert 'start-date' in result.output.lower() or 'end-date' in result.output.lower()
    
    def test_generate_missing_path(self):
        """Test generate command fails without path when not using config."""
        result = self.runner.invoke(cli, [
            'generate',
            '--start-date', '2024-01-01',
            '--end-date', '2024-01-07',
        ])
        assert result.exit_code != 0
        assert 'path' in result.output.lower()
    
    def test_generate_missing_dates(self):
        """Test generate command fails without dates."""
        result = self.runner.invoke(cli, [
            'generate',
            '--path', './test-repo',
        ])
        assert result.exit_code != 0
        assert 'date' in result.output.lower()
    
    def test_push_missing_path_or_config(self):
        """Test push command fails without path or config."""
        result = self.runner.invoke(cli, ['push'])
        assert result.exit_code != 0
        assert 'path' in result.output.lower() or 'config' in result.output.lower()
    
    def test_init_creates_repository(self, tmp_path):
        """Test init command creates a repository."""
        repo_path = tmp_path / "test-repo"
        
        result = self.runner.invoke(cli, [
            'init',
            '--path', str(repo_path),
            '--author-name', 'Test User',
            '--author-email', 'test@example.com',
        ])
        
        assert result.exit_code == 0
        assert 'initialized successfully' in result.output.lower()
        assert repo_path.exists()
        assert (repo_path / '.git').exists()
        assert (repo_path / 'README.md').exists()
    
    def test_init_with_remote(self, tmp_path):
        """Test init command with remote URL."""
        repo_path = tmp_path / "test-repo-remote"
        
        result = self.runner.invoke(cli, [
            'init',
            '--path', str(repo_path),
            '--remote', 'https://github.com/user/repo.git',
            '--author-name', 'Test User',
            '--author-email', 'test@example.com',
        ])
        
        assert result.exit_code == 0
        assert 'initialized successfully' in result.output.lower()
    
    def test_generate_dry_run(self, tmp_path):
        """Test generate command with dry run."""
        repo_path = tmp_path / "dry-run-repo"
        
        # First initialize the repository
        self.runner.invoke(cli, [
            'init',
            '--path', str(repo_path),
            '--author-name', 'Test User',
            '--author-email', 'test@example.com',
        ])
        
        # Then run generate in dry-run mode
        result = self.runner.invoke(cli, [
            'generate',
            '--path', str(repo_path),
            '--start-date', '2024-01-01',
            '--end-date', '2024-01-07',
            '--pattern', 'linear',
            '--dry-run',
        ])
        
        assert result.exit_code == 0
        assert 'DRY RUN' in result.output
        assert 'complete' in result.output.lower()
    
    def test_preview_from_config_file(self, tmp_path):
        """Test preview command with config file."""
        config_content = """
repository:
  path: ./test-repo
pattern:
  pattern_type: wave
  start_date: '2024-01-01T00:00:00'
  end_date: '2024-01-14T00:00:00'
  min_commits_per_day: 1
  max_commits_per_day: 5
"""
        config_file = tmp_path / "config.yaml"
        config_file.write_text(config_content)
        
        result = self.runner.invoke(cli, [
            'preview',
            '--config', str(config_file),
        ])
        
        assert result.exit_code == 0
        assert 'Pattern: wave' in result.output
    
    def test_status_help(self):
        """Test status command help."""
        result = self.runner.invoke(cli, ['status', '--help'])
        assert result.exit_code == 0
        assert '--path' in result.output
    
    def test_status_valid_repository(self, tmp_path):
        """Test status command on a valid repository."""
        repo_path = tmp_path / "status-repo"
        
        # First initialize the repository
        self.runner.invoke(cli, [
            'init',
            '--path', str(repo_path),
            '--author-name', 'Test User',
            '--author-email', 'test@example.com',
        ])
        
        # Then check status
        result = self.runner.invoke(cli, [
            'status',
            '--path', str(repo_path),
        ])
        
        assert result.exit_code == 0
        assert 'Repository Status' in result.output
        assert 'valid' in result.output.lower()
    
    def test_status_nonexistent_path(self, tmp_path):
        """Test status command on nonexistent path."""
        result = self.runner.invoke(cli, [
            'status',
            '--path', str(tmp_path / "nonexistent"),
        ])
        
        assert result.exit_code != 0
        assert 'Not a Git repository' in result.output

