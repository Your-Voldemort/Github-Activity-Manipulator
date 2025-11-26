"""Property-based tests for configuration serialization and deserialization."""

from datetime import datetime, timedelta
import tempfile
from pathlib import Path

from hypothesis import given, strategies as st
import pytest

from github_activity_manipulator.models import (
    ApplicationConfig,
    PatternConfig,
    RepositoryConfig,
)


# Custom strategies for generating valid test data
@st.composite
def valid_email(draw):
    """Generate a valid email address."""
    username = draw(st.text(min_size=1, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))))
    domain = draw(st.text(min_size=1, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))))
    tld = draw(st.sampled_from(['com', 'org', 'net', 'edu']))
    return f"{username}@{domain}.{tld}"


@st.composite
def valid_pattern_config(draw):
    """Generate a valid PatternConfig."""
    pattern_type = draw(st.sampled_from(['linear', 'random', 'wave']))
    
    # Generate dates that are reasonable
    start_date = draw(st.datetimes(
        min_value=datetime(2020, 1, 1),
        max_value=datetime(2025, 1, 1)
    ))
    
    # End date is 1 to 365 days after start date
    days_diff = draw(st.integers(min_value=1, max_value=365))
    end_date = start_date + timedelta(days=days_diff)
    
    min_commits = draw(st.integers(min_value=0, max_value=10))
    max_commits = draw(st.integers(min_value=min_commits, max_value=20))
    
    return PatternConfig(
        pattern_type=pattern_type,
        start_date=start_date,
        end_date=end_date,
        min_commits_per_day=min_commits,
        max_commits_per_day=max_commits,
    )


@st.composite
def valid_repository_config(draw):
    """Generate a valid RepositoryConfig."""
    path = draw(st.text(min_size=1, max_size=50, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), whitelist_characters='/-_.')))
    
    # Optional remote URL
    has_remote = draw(st.booleans())
    remote_url = None
    if has_remote:
        repo_name = draw(st.text(min_size=1, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), whitelist_characters='-_')))
        user_name = draw(st.text(min_size=1, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'), whitelist_characters='-_')))
        remote_url = f"https://github.com/{user_name}/{repo_name}.git"
    
    # Optional author info
    has_author = draw(st.booleans())
    author_name = None
    author_email = None
    if has_author:
        author_name = draw(st.text(min_size=1, max_size=30, alphabet=st.characters(whitelist_categories=('Lu', 'Ll'), whitelist_characters=' ')))
        author_email = draw(valid_email())
    
    remote_name = draw(st.sampled_from(['origin', 'upstream', 'github']))
    branch = draw(st.sampled_from(['main', 'master', 'develop']))
    
    return RepositoryConfig(
        path=path,
        remote_url=remote_url,
        remote_name=remote_name,
        branch=branch,
        author_name=author_name,
        author_email=author_email,
    )


@st.composite
def valid_application_config(draw):
    """Generate a valid ApplicationConfig."""
    repository = draw(valid_repository_config())
    pattern = draw(valid_pattern_config())
    
    # Optional file template
    has_template = draw(st.booleans())
    file_template = None
    if has_template:
        file_template = draw(st.text(min_size=1, max_size=100))
    
    commit_message_template = draw(st.text(min_size=1, max_size=100))
    force_push = draw(st.booleans())
    
    return ApplicationConfig(
        repository=repository,
        pattern=pattern,
        file_template=file_template,
        commit_message_template=commit_message_template,
        force_push=force_push,
    )


# Feature: github-activity-manipulator, Property 8: Configuration round-trip
@given(config=valid_application_config())
def test_json_round_trip(config):
    """
    Property 8: Configuration round-trip
    
    For any valid pattern configuration, serializing to a file and then 
    parsing back SHALL produce an equivalent configuration.
    
    Validates: Requirements 2.4
    """
    # Serialize to JSON string
    json_str = config.to_json()
    
    # Deserialize from JSON string
    restored_config = ApplicationConfig.from_json(json_str=json_str)
    
    # Verify the configurations are equivalent
    assert restored_config.to_dict() == config.to_dict()
    
    # Also verify individual components
    assert restored_config.repository.path == config.repository.path
    assert restored_config.repository.remote_url == config.repository.remote_url
    assert restored_config.repository.remote_name == config.repository.remote_name
    assert restored_config.repository.branch == config.repository.branch
    assert restored_config.repository.author_name == config.repository.author_name
    assert restored_config.repository.author_email == config.repository.author_email
    
    assert restored_config.pattern.pattern_type == config.pattern.pattern_type
    assert restored_config.pattern.start_date == config.pattern.start_date
    assert restored_config.pattern.end_date == config.pattern.end_date
    assert restored_config.pattern.min_commits_per_day == config.pattern.min_commits_per_day
    assert restored_config.pattern.max_commits_per_day == config.pattern.max_commits_per_day
    
    assert restored_config.file_template == config.file_template
    assert restored_config.commit_message_template == config.commit_message_template
    assert restored_config.force_push == config.force_push


# Feature: github-activity-manipulator, Property 8: Configuration round-trip
@given(config=valid_application_config())
def test_yaml_round_trip(config):
    """
    Property 8: Configuration round-trip
    
    For any valid pattern configuration, serializing to a file and then 
    parsing back SHALL produce an equivalent configuration.
    
    Validates: Requirements 2.4
    """
    # Serialize to YAML string
    yaml_str = config.to_yaml()
    
    # Deserialize from YAML string
    restored_config = ApplicationConfig.from_yaml(yaml_str=yaml_str)
    
    # Verify the configurations are equivalent
    assert restored_config.to_dict() == config.to_dict()


# Feature: github-activity-manipulator, Property 8: Configuration round-trip
@given(config=valid_application_config())
def test_json_file_round_trip(config):
    """
    Property 8: Configuration round-trip
    
    For any valid pattern configuration, serializing to a file and then 
    parsing back SHALL produce an equivalent configuration.
    
    Validates: Requirements 2.4
    """
    # Create a temporary file using tempfile
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json_file = f.name
    
    try:
        # Serialize to JSON file
        config.to_json(file_path=json_file)
        
        # Verify file was created
        assert Path(json_file).exists()
        
        # Deserialize from JSON file
        restored_config = ApplicationConfig.from_json(file_path=json_file)
        
        # Verify the configurations are equivalent
        assert restored_config.to_dict() == config.to_dict()
    finally:
        # Cleanup
        if Path(json_file).exists():
            Path(json_file).unlink()


# Feature: github-activity-manipulator, Property 8: Configuration round-trip
@given(config=valid_application_config())
def test_yaml_file_round_trip(config):
    """
    Property 8: Configuration round-trip
    
    For any valid pattern configuration, serializing to a file and then 
    parsing back SHALL produce an equivalent configuration.
    
    Validates: Requirements 2.4
    """
    # Create a temporary file using tempfile
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        yaml_file = f.name
    
    try:
        # Serialize to YAML file
        config.to_yaml(file_path=yaml_file)
        
        # Verify file was created
        assert Path(yaml_file).exists()
        
        # Deserialize from YAML file
        restored_config = ApplicationConfig.from_yaml(file_path=yaml_file)
        
        # Verify the configurations are equivalent
        assert restored_config.to_dict() == config.to_dict()
    finally:
        # Cleanup
        if Path(yaml_file).exists():
            Path(yaml_file).unlink()
