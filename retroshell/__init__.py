"""
RetroShell - A zero-dependency retro terminal UI library for Python

Features:
- Pure Python terminal control (no external dependencies)
- Rich/Textual-inspired ANSI escape sequences
- Cross-platform key parsing
- RGB to ANSI color conversion
- Live display with threading
- Proper alternate screen handling
- Container-based layouts with Rich-like API
"""

# Core application and widgets
from .app import RetroApp, create_app

# New modular layout system
from .layout import Layout, Live, LayoutRenderer
from .widget import Widget, Panel, Button, TextInput

# Terminal control system
from .terminal import TerminalApp, TerminalManager, LiveDisplay, KeyParser

# Configuration and styling
from .config.loader import RetroConfigCompat as RetroConfig, ColorSystem, get_color_profile
from .styles import StyledWidget

__version__ = "1.0.0"
__all__ = [
    # Core app classes
    "RetroApp", "create_app", "TerminalApp",
    
    # New layout system
    "Layout", "Widget", "Panel", "Button", "TextInput", "Live", "LayoutRenderer",
    
    # Terminal control 
    "TerminalManager", "LiveDisplay", "KeyParser",
    
    # Configuration and styling
    "RetroConfig", "StyledWidget", "ColorSystem",
]