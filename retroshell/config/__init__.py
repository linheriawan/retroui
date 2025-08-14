"""
RetroShell Configuration System
Provides unified access to sequences, colors, themes, and settings
"""

from .loader import (
    # Terminal sequences
    seq, key, keys,
    
    # Colors  
    color, colors, palette,
    
    # Themes
    theme, themes,
    
    # Config
    config, get_config
)

__all__ = [
    'seq', 'key', 'keys',           # Terminal sequences
    'color', 'colors', 'palette',   # Color system  
    'theme', 'themes',              # Theme system
    'config', 'get_config'          # General config
]