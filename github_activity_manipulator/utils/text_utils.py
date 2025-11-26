"""Text formatting and display utilities."""

from typing import List


def create_box(title: str, content: List[str], width: int = 70) -> str:
    """Create a boxed text display.
    
    Args:
        title: Box title
        content: List of content lines
        width: Box width in characters
        
    Returns:
        Formatted box as string
    """
    lines = []
    
    # Top border
    lines.append("┌" + "─" * (width - 2) + "┐")
    
    # Title
    if title:
        title_padded = f" {title} ".center(width - 2)
        lines.append("│" + title_padded + "│")
        lines.append("├" + "─" * (width - 2) + "┤")
    
    # Content
    for line in content:
        # Truncate or pad line to fit width
        if len(line) > width - 4:
            line = line[:width - 7] + "..."
        line_padded = f" {line}".ljust(width - 2)
        lines.append("│" + line_padded + "│")
    
    # Bottom border
    lines.append("└" + "─" * (width - 2) + "┘")
    
    return "\n".join(lines)


def format_list(items: List[str], bullet: str = "•") -> str:
    """Format a list with bullets.
    
    Args:
        items: List of items
        bullet: Bullet character
        
    Returns:
        Formatted list as string
    """
    return "\n".join([f"{bullet} {item}" for item in items])


def truncate_string(text: str, max_length: int, suffix: str = "...") -> str:
    """Truncate a string to a maximum length.
    
    Args:
        text: String to truncate
        max_length: Maximum length
        suffix: Suffix to add if truncated
        
    Returns:
        Truncated string
    """
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix
