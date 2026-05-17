"""Pattern generators for commit distribution."""

import math
import random
import logging
from datetime import datetime, timedelta
from typing import Dict, List

from github_activity_manipulator.models import PatternConfig

logger = logging.getLogger(__name__)


class PatternGenerator:
    """Generate commit distribution patterns based on configuration."""
    
    def __init__(self, config: PatternConfig):
        """Initialize the pattern generator.
        
        Args:
            config: Pattern configuration
        """
        self.config = config
        self.config.validate()
        
        logger.info(f"Initialized PatternGenerator with pattern type: {config.pattern_type}")
        logger.debug(f"Date range: {config.start_date.date()} to {config.end_date.date()}")
        logger.debug(f"Commits per day: {config.min_commits_per_day}-{config.max_commits_per_day}")
    
    def generate(self) -> Dict[datetime, int]:
        """Generate commit distribution based on pattern type.
        
        Returns:
            Dictionary mapping dates to number of commits
            
        Raises:
            ValueError: If pattern type is invalid
        """
        pattern_type = self.config.pattern_type.lower()
        
        logger.debug(f"Generating {pattern_type} pattern")
        
        if pattern_type == 'linear':
            result = self._generate_linear()
        elif pattern_type == 'random':
            result = self._generate_random()
        elif pattern_type == 'wave':
            result = self._generate_wave()
        elif pattern_type == 'custom':
            result = self._generate_custom()
        else:
            logger.error(f"Unknown pattern type: {pattern_type}")
            raise ValueError(f"Unknown pattern type: {pattern_type}")
        
        total_commits = sum(result.values())
        logger.info(f"Generated pattern with {len(result)} days and {total_commits} total commits")
        
        return result
    
    def _generate_linear(self) -> Dict[datetime, int]:
        """Generate linear (evenly distributed) pattern.
        
        Returns:
            Dictionary mapping dates to number of commits
        """
        logger.debug("Generating linear pattern")
        distribution = {}
        current_date = self.config.start_date
        
        # Calculate average commits per day
        avg_commits = (self.config.min_commits_per_day + self.config.max_commits_per_day) // 2
        logger.debug(f"Average commits per day: {avg_commits}")
        
        while current_date <= self.config.end_date:
            distribution[current_date] = avg_commits
            current_date += timedelta(days=1)
        
        return distribution
    
    def _generate_random(self) -> Dict[datetime, int]:
        """Generate random distribution pattern.
        
        Returns:
            Dictionary mapping dates to number of commits
        """
        logger.debug("Generating random pattern")
        distribution = {}
        current_date = self.config.start_date
        
        while current_date <= self.config.end_date:
            # Random number of commits between min and max
            num_commits = random.randint(
                self.config.min_commits_per_day,
                self.config.max_commits_per_day
            )
            distribution[current_date] = num_commits
            current_date += timedelta(days=1)
        
        return distribution
    
    def _generate_wave(self) -> Dict[datetime, int]:
        """Generate wave (sinusoidal) pattern.
        
        Returns:
            Dictionary mapping dates to number of commits
        """
        logger.debug("Generating wave pattern")
        distribution = {}
        current_date = self.config.start_date
        
        # Calculate total days
        total_days = (self.config.end_date - current_date).days + 1
        logger.debug(f"Wave pattern over {total_days} days")
        
        # Wave parameters
        min_commits = self.config.min_commits_per_day
        max_commits = self.config.max_commits_per_day
        amplitude = (max_commits - min_commits) / 2
        offset = min_commits + amplitude
        
        day_index = 0
        while current_date <= self.config.end_date:
            # Sinusoidal wave with period of total_days
            # One complete cycle over the entire date range
            angle = (2 * math.pi * day_index) / total_days
            num_commits = int(offset + amplitude * math.sin(angle))
            
            # Ensure commits are within bounds
            num_commits = max(min_commits, min(max_commits, num_commits))
            
            distribution[current_date] = num_commits
            current_date += timedelta(days=1)
            day_index += 1
        
        return distribution
    
    def _generate_custom(self) -> Dict[datetime, int]:
        """Generate custom pattern from configuration.
        
        Returns:
            Dictionary mapping dates to number of commits
            
        Raises:
            ValueError: If custom distribution is not provided
        """
        logger.debug("Generating custom pattern")
        
        if not self.config.custom_distribution:
            logger.error("Custom pattern requires custom_distribution")
            raise ValueError("Custom pattern requires custom_distribution to be set")
        
        distribution = {}
        
        # Convert string dates to datetime objects
        for date_str, count in self.config.custom_distribution.items():
            try:
                date = datetime.fromisoformat(date_str)
                distribution[date] = count
            except ValueError as e:
                logger.error(f"Invalid date format in custom distribution: {date_str}")
                raise ValueError(f"Invalid date format in custom distribution: {date_str}") from e
        
        logger.debug(f"Custom pattern loaded with {len(distribution)} dates")
        return distribution
    
    def get_total_commits(self) -> int:
        """Calculate total number of commits in the pattern.
        
        Returns:
            Total number of commits
        """
        distribution = self.generate()
        return sum(distribution.values())
    
    def get_date_range(self) -> tuple[datetime, datetime]:
        """Get the date range covered by this pattern.
        
        Returns:
            Tuple of (start_date, end_date)
        """
        return (self.config.start_date, self.config.end_date)


def preview_pattern(config: PatternConfig, max_width: int = 50) -> List[str]:
    """Generate a text-based preview of the commit pattern.
    
    Args:
        config: Pattern configuration
        max_width: Maximum width of the visualization
        
    Returns:
        List of strings representing the pattern visualization
    """
    generator = PatternGenerator(config)
    distribution = generator.generate()
    
    if not distribution:
        return ["No commits in pattern"]
    
    # Get max commits for scaling
    max_commits = max(distribution.values())
    
    # Generate visualization
    lines = []
    lines.append(f"Pattern: {config.pattern_type}")
    lines.append(f"Date Range: {config.start_date.date()} to {config.end_date.date()}")
    lines.append(f"Total Commits: {sum(distribution.values())}")
    lines.append("")
    
    # Create bar chart
    for date, count in sorted(distribution.items()):
        # Scale bar width
        bar_width = int((count / max_commits) * max_width) if max_commits > 0 else 0
        bar = "█" * bar_width
        lines.append(f"{date.strftime('%Y-%m-%d')}: {bar} ({count})")
    
    return lines
