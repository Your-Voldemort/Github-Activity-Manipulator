"""Unit tests for pattern generator."""

from datetime import datetime, timedelta
import pytest

from github_activity_manipulator.generators import PatternGenerator
from github_activity_manipulator.models import PatternConfig


class TestPatternGenerator:
    """Test the PatternGenerator class."""
    
    def test_linear_pattern_generation(self):
        """Test linear pattern generates evenly distributed commits."""
        config = PatternConfig(
            pattern_type='linear',
            start_date=datetime(2024, 1, 1),
            end_date=datetime(2024, 1, 5),
            min_commits_per_day=2,
            max_commits_per_day=4,
        )
        
        generator = PatternGenerator(config)
        distribution = generator.generate()
        
        # Should have 5 days
        assert len(distribution) == 5
        
        # All days should have the average (3 commits)
        for count in distribution.values():
            assert count == 3
    
    def test_random_pattern_generation(self):
        """Test random pattern generates commits within bounds."""
        config = PatternConfig(
            pattern_type='random',
            start_date=datetime(2024, 1, 1),
            end_date=datetime(2024, 1, 10),
            min_commits_per_day=1,
            max_commits_per_day=5,
        )
        
        generator = PatternGenerator(config)
        distribution = generator.generate()
        
        # Should have 10 days
        assert len(distribution) == 10
        
        # All counts should be within bounds
        for count in distribution.values():
            assert 1 <= count <= 5
    
    def test_wave_pattern_generation(self):
        """Test wave pattern generates sinusoidal distribution."""
        config = PatternConfig(
            pattern_type='wave',
            start_date=datetime(2024, 1, 1),
            end_date=datetime(2024, 1, 31),
            min_commits_per_day=1,
            max_commits_per_day=10,
        )
        
        generator = PatternGenerator(config)
        distribution = generator.generate()
        
        # Should have 31 days
        assert len(distribution) == 31
        
        # All counts should be within bounds
        for count in distribution.values():
            assert 1 <= count <= 10
    
    def test_custom_pattern_generation(self):
        """Test custom pattern uses provided distribution."""
        custom_dist = {
            '2024-01-01': 3,
            '2024-01-02': 5,
            '2024-01-03': 2,
        }
        
        config = PatternConfig(
            pattern_type='custom',
            start_date=datetime(2024, 1, 1),
            end_date=datetime(2024, 1, 3),
            custom_distribution=custom_dist,
        )
        
        generator = PatternGenerator(config)
        distribution = generator.generate()
        
        # Should match custom distribution
        assert len(distribution) == 3
        assert distribution[datetime(2024, 1, 1)] == 3
        assert distribution[datetime(2024, 1, 2)] == 5
        assert distribution[datetime(2024, 1, 3)] == 2
    
    def test_get_total_commits(self):
        """Test total commits calculation."""
        config = PatternConfig(
            pattern_type='linear',
            start_date=datetime(2024, 1, 1),
            end_date=datetime(2024, 1, 5),
            min_commits_per_day=2,
            max_commits_per_day=4,
        )
        
        generator = PatternGenerator(config)
        total = generator.get_total_commits()
        
        # 5 days * 3 commits = 15
        assert total == 15
    
    def test_get_date_range(self):
        """Test date range retrieval."""
        start = datetime(2024, 1, 1)
        end = datetime(2024, 1, 31)
        
        config = PatternConfig(
            pattern_type='linear',
            start_date=start,
            end_date=end,
        )
        
        generator = PatternGenerator(config)
        date_range = generator.get_date_range()
        
        assert date_range == (start, end)
    
    def test_invalid_pattern_type(self):
        """Test that invalid pattern type raises error during validation."""
        config = PatternConfig(
            pattern_type='invalid',
            start_date=datetime(2024, 1, 1),
            end_date=datetime(2024, 1, 5),
        )
        
        # Validation should raise error before generator is created
        with pytest.raises(ValueError, match="Pattern type must be one of"):
            PatternGenerator(config)
    
    def test_custom_pattern_without_distribution(self):
        """Test custom pattern without distribution raises error."""
        config = PatternConfig(
            pattern_type='custom',
            start_date=datetime(2024, 1, 1),
            end_date=datetime(2024, 1, 5),
        )
        
        with pytest.raises(ValueError, match="custom_distribution"):
            config.validate()
