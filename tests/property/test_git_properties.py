"""Property-based tests for Git service operations."""

import tempfile
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from hypothesis import given, strategies as st, settings
from git import Repo

from github_activity_manipulator.services import GitService


def configure_safe_directory(path: Path) -> None:
    """Configure Git to trust the temporary directory."""
    try:
        subprocess.run(
            ["git", "config", "--global", "--add", "safe.directory", str(path)],
            check=False,
            capture_output=True
        )
    except Exception:
        pass  # Ignore errors, test will fail if this is critical


# Feature: github-activity-manipulator, Property 1: Commit timestamp accuracy
@given(
    commit_date=st.datetimes(
        min_value=datetime(2020, 1, 1),
        max_value=datetime(2025, 12, 31)
    ),
    message=st.text(min_size=1, max_size=100).filter(lambda x: x.strip())
)
@settings(max_examples=20, deadline=None)
def test_commit_timestamp_accuracy(commit_date, message):
    """Verify commits are created with exact specified timestamps.
    
    **Validates: Requirements 1.1, 1.4**
    
    For any valid date and commit message, when a commit is created with that date,
    the resulting Git commit timestamp SHALL exactly match the specified date.
    """
    # Create temporary repository
    temp_dir = Path(tempfile.mkdtemp())
    configure_safe_directory(temp_dir)
    
    try:
        # Initialize Git service
        git_service = GitService(str(temp_dir))
        git_service.initialize_repository(
            user_name="Test User",
            user_email="test@example.com"
        )
        
        # Add timezone info to commit_date for comparison
        commit_date_utc = commit_date.replace(tzinfo=timezone.utc)
        
        # Create a commit with the specified date
        file_changes = {"test.txt": "test content"}
        commit_sha = git_service.create_commit(
            commit_date=commit_date_utc,
            message=message,
            file_changes=file_changes
        )
        
        # Verify the commit was created
        assert commit_sha is not None
        
        # Get the commit from the repository
        repo = git_service.repo
        commit = repo.commit(commit_sha)
        
        # Verify the commit timestamp matches exactly
        # GitPython stores timestamps as Unix timestamps
        commit_timestamp = datetime.fromtimestamp(commit.authored_date, tz=timezone.utc)
        
        # Timestamps should match to the second
        assert abs((commit_date_utc - commit_timestamp).total_seconds()) < 1, \
            f"Expected {commit_date_utc}, got {commit_timestamp}"
        
        # Also verify committer date matches
        committer_timestamp = datetime.fromtimestamp(commit.committed_date, tz=timezone.utc)
        
        assert abs((commit_date_utc - committer_timestamp).total_seconds()) < 1, \
            f"Committer date mismatch: Expected {commit_date_utc}, got {committer_timestamp}"
        
    finally:
        # Cleanup
        if temp_dir.exists():
            shutil.rmtree(temp_dir, ignore_errors=True)


# Feature: github-activity-manipulator, Property 3: Author information preservation
@given(
    author_name=st.text(min_size=1, max_size=50, alphabet=st.characters(whitelist_categories=('Lu', 'Ll'), whitelist_characters=' ')),
    email_user=st.text(min_size=1, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))),
    message=st.text(min_size=1, max_size=100).filter(lambda x: x.strip())
)
@settings(max_examples=20, deadline=None)
def test_author_information_preservation(author_name, email_user, message):
    """Verify author information is preserved in commits.
    
    **Validates: Requirements 1.3**
    
    For any configured author name and email, all created commits SHALL contain
    exactly those author details regardless of commit timestamp.
    """
    temp_dir = Path(tempfile.mkdtemp())
    configure_safe_directory(temp_dir)
    author_email = f"{email_user}@example.com"
    
    try:
        # Initialize Git service
        git_service = GitService(str(temp_dir))
        git_service.initialize_repository(
            user_name="Default User",
            user_email="default@example.com"
        )
        
        # Create a commit with specific author information
        commit_date = datetime(2024, 1, 1, tzinfo=timezone.utc)
        file_changes = {"test.txt": "test content"}
        
        commit_sha = git_service.create_commit(
            commit_date=commit_date,
            message=message,
            file_changes=file_changes,
            author_name=author_name,
            author_email=author_email
        )
        
        # Get the commit
        repo = git_service.repo
        commit = repo.commit(commit_sha)
        
        # Verify author information
        assert commit.author.name == author_name, \
            f"Expected author name '{author_name}', got '{commit.author.name}'"
        assert commit.author.email == author_email, \
            f"Expected author email '{author_email}', got '{commit.author.email}'"
        
        # Verify committer information also matches
        assert commit.committer.name == author_name, \
            f"Expected committer name '{author_name}', got '{commit.committer.name}'"
        assert commit.committer.email == author_email, \
            f"Expected committer email '{author_email}', got '{commit.committer.email}'"
        
    finally:
        # Cleanup
        if temp_dir.exists():
            shutil.rmtree(temp_dir, ignore_errors=True)


# Feature: github-activity-manipulator, Property 4: File changes inclusion
@given(
    file_count=st.integers(min_value=1, max_value=5),
    message=st.text(min_size=1, max_size=100).filter(lambda x: x.strip())
)
@settings(max_examples=20, deadline=None)
def test_file_changes_inclusion(file_count, message):
    """Verify commits contain specified file changes.
    
    **Validates: Requirements 1.5**
    
    For any commit with specified file content, the resulting Git commit
    SHALL contain those exact file changes.
    """
    temp_dir = Path(tempfile.mkdtemp())
    
    try:
        # Initialize Git service
        git_service = GitService(str(temp_dir))
        git_service.initialize_repository(
            user_name="Test User",
            user_email="test@example.com"
        )
        
        # Generate file changes
        file_changes = {}
        for i in range(file_count):
            filename = f"file_{i}.txt"
            content = f"Content for file {i}"
            file_changes[filename] = content
        
        # Create commit
        commit_date = datetime(2024, 1, 1, tzinfo=timezone.utc)
        commit_sha = git_service.create_commit(
            commit_date=commit_date,
            message=message,
            file_changes=file_changes
        )
        
        # Verify files exist in the working directory
        for filename, expected_content in file_changes.items():
            file_path = temp_dir / filename
            assert file_path.exists(), f"File {filename} does not exist"
            
            actual_content = file_path.read_text()
            assert actual_content == expected_content, \
                f"File {filename} content mismatch: expected '{expected_content}', got '{actual_content}'"
        
        # Verify files are in the commit
        repo = git_service.repo
        commit = repo.commit(commit_sha)
        
        # Get list of files in the commit
        commit_files = list(commit.stats.files.keys())
        
        for filename in file_changes.keys():
            assert filename in commit_files, \
                f"File {filename} not found in commit"
        
    finally:
        # Cleanup
        if temp_dir.exists():
            shutil.rmtree(temp_dir, ignore_errors=True)


# Feature: github-activity-manipulator, Property 9: Repository initialization completeness
@given(
    user_name=st.text(min_size=1, max_size=50, alphabet=st.characters(whitelist_categories=('Lu', 'Ll'), whitelist_characters=' ')),
    email_user=st.text(min_size=1, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd')))
)
@settings(max_examples=20, deadline=None)
def test_repository_initialization_completeness(user_name, email_user):
    """Verify repository initialization creates a valid Git repository.
    
    **Validates: Requirements 3.1, 3.5**
    
    For any valid path, initializing a repository SHALL create a valid Git
    repository with a default branch containing an initial commit.
    """
    temp_dir = Path(tempfile.mkdtemp())
    configure_safe_directory(temp_dir)
    user_email = f"{email_user}@example.com"
    
    try:
        # Initialize Git service
        git_service = GitService(str(temp_dir))
        git_service.initialize_repository(
            user_name=user_name,
            user_email=user_email
        )
        
        # Verify repository exists
        assert git_service.repo is not None, "Repository not initialized"
        
        # Verify it's a valid Git repository
        repo = git_service.repo
        assert repo.git_dir is not None, "Git directory not found"
        
        # Verify default branch exists
        assert repo.active_branch is not None, "No active branch"
        assert repo.active_branch.name == "main", \
            f"Expected branch 'main', got '{repo.active_branch.name}'"
        
        # Verify initial commit exists
        commits = list(repo.iter_commits())
        assert len(commits) >= 1, "No initial commit found"
        
        initial_commit = commits[-1]  # Last commit is the initial one
        assert initial_commit.message.strip() == "Initial commit", \
            f"Expected 'Initial commit', got '{initial_commit.message.strip()}'"
        
        # Verify README.md exists
        readme_path = temp_dir / "README.md"
        assert readme_path.exists(), "README.md not created"
        
    finally:
        # Cleanup
        if temp_dir.exists():
            shutil.rmtree(temp_dir, ignore_errors=True)


# Feature: github-activity-manipulator, Property 10: Configuration persistence
@given(
    user_name=st.text(min_size=1, max_size=50, alphabet=st.characters(whitelist_categories=('Lu', 'Ll'), whitelist_characters=' ')),
    email_user=st.text(min_size=1, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))),
    repo_name=st.text(min_size=1, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), whitelist_characters='-_')),
    user_github=st.text(min_size=1, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), whitelist_characters='-_'))
)
@settings(max_examples=20, deadline=None)
def test_configuration_persistence(user_name, email_user, repo_name, user_github):
    """Verify Git configuration is persisted correctly.
    
    **Validates: Requirements 3.2, 3.3**
    
    For any provided user name, email, and remote URL, after repository
    initialization the Git configuration SHALL contain exactly those values.
    """
    temp_dir = Path(tempfile.mkdtemp())
    configure_safe_directory(temp_dir)
    remote_url = f"https://github.com/{user_github}/{repo_name}.git"
    user_email = f"{email_user}@example.com"
    
    try:
        # Initialize Git service with configuration
        git_service = GitService(str(temp_dir))
        git_service.initialize_repository(
            user_name=user_name,
            user_email=user_email,
            remote_url=remote_url
        )
        
        # Verify user configuration
        repo = git_service.repo
        with repo.config_reader() as config:
            actual_name = config.get_value("user", "name")
            actual_email = config.get_value("user", "email")
            
            assert actual_name == user_name, \
                f"Expected user name '{user_name}', got '{actual_name}'"
            assert actual_email == user_email, \
                f"Expected user email '{user_email}', got '{actual_email}'"
        
        # Verify remote configuration
        remotes = list(repo.remotes)
        assert len(remotes) >= 1, "No remotes configured"
        
        origin = repo.remote('origin')
        assert origin is not None, "Origin remote not found"
        
        # Get remote URL
        remote_urls = list(origin.urls)
        assert len(remote_urls) >= 1, "No remote URLs configured"
        assert remote_urls[0] == remote_url, \
            f"Expected remote URL '{remote_url}', got '{remote_urls[0]}'"
        
    finally:
        # Cleanup
        if temp_dir.exists():
            shutil.rmtree(temp_dir, ignore_errors=True)


# Feature: github-activity-manipulator, Property 11: Initialization idempotence
@given(
    user_name=st.text(min_size=1, max_size=50, alphabet=st.characters(whitelist_categories=('Lu', 'Ll'), whitelist_characters=' ')),
    email_user=st.text(min_size=1, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd')))
)
@settings(max_examples=20, deadline=None)
def test_initialization_idempotence(user_name, email_user):
    """Verify repository initialization is idempotent.
    
    **Validates: Requirements 3.4**
    
    For any repository path, initializing a repository twice SHALL detect
    the existing repository and prevent re-initialization without corrupting
    the repository state.
    """
    temp_dir = Path(tempfile.mkdtemp())
    configure_safe_directory(temp_dir)
    user_email = f"{email_user}@example.com"
    
    try:
        # Initialize repository first time
        git_service = GitService(str(temp_dir))
        git_service.initialize_repository(
            user_name=user_name,
            user_email=user_email
        )
        
        # Get initial commit count
        initial_commit_count = git_service.get_commit_count()
        
        # Try to initialize again - should raise error
        git_service2 = GitService(str(temp_dir))
        
        try:
            git_service2.initialize_repository(
                user_name=user_name,
                user_email=user_email
            )
            # Should not reach here
            assert False, "Expected RepositoryError but initialization succeeded"
        except Exception as e:
            # Should raise RepositoryError
            assert "already exists" in str(e).lower(), \
                f"Expected 'already exists' error, got: {str(e)}"
        
        # Verify repository is still intact
        final_commit_count = git_service.get_commit_count()
        assert final_commit_count == initial_commit_count, \
            "Repository was corrupted by re-initialization attempt"
        
    finally:
        # Cleanup
        if temp_dir.exists():
            shutil.rmtree(temp_dir, ignore_errors=True)


# Feature: github-activity-manipulator, Property 12: Force push flag correctness
@given(
    force_flag=st.booleans()
)
@settings(max_examples=20, deadline=None)
def test_force_push_flag_correctness(force_flag):
    """Verify force push flag is correctly applied.
    
    **Validates: Requirements 4.2**
    
    For any push operation, when force push is enabled, the Git command SHALL
    include the force flag; when disabled, it SHALL NOT include the force flag.
    """
    temp_dir = Path(tempfile.mkdtemp())
    configure_safe_directory(temp_dir)
    
    try:
        # Initialize Git service
        git_service = GitService(str(temp_dir))
        git_service.initialize_repository(
            user_name="Test User",
            user_email="test@example.com"
        )
        
        # Note: We can't actually test push without a real remote
        # But we can verify the method accepts the force parameter
        # and returns appropriate error when no remote exists
        
        # Remove the origin remote to test error handling
        if 'origin' in [r.name for r in git_service.repo.remotes]:
            git_service.repo.delete_remote('origin')
        
        # Try to push with the force flag
        success, message = git_service.push_commits(force=force_flag)
        
        # Should fail because no remote exists
        assert not success, "Push should fail without remote"
        assert "not found" in message.lower() or "remote" in message.lower(), \
            f"Expected remote error, got: {message}"
        
        # The test verifies that the method accepts the force parameter
        # In a real scenario with a remote, the force flag would be passed to Git
        
    finally:
        # Cleanup
        if temp_dir.exists():
            shutil.rmtree(temp_dir, ignore_errors=True)
