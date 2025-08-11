"""
RetroShell - A zero-dependency retro terminal UI library for Python

Features:
- Pure Python terminal control (no external dependencies)
- Rich/Textual-inspired ANSI escape sequences
- Cross-platform key parsing
- RGB to ANSI color conversion
- Live display with threading
- Proper alternate screen handling
"""

# Core application and widgets
from .app import RetroApp, create_app
from .widgets import Widget, Panel, Button, TextInput

# Zero-dependency terminal control system
from .terminal_manager import TerminalManager, TerminalApp
from .terminal_control import TerminalControl
from .key_parser import KeyParser, Keys
from .color_system import Color, ColorProfile, get_color_profile, style_text
from .live_display import LiveDisplay, create_live_display

# Layout and styling
from .flow_layout import FlowLayoutEngine, FlowContainer
from .styles import StyleSheet, create_default_stylesheet, Colors
from .config import RetroConfig

# Optional legacy layout (if it exists)
try:
    from .layout import LayoutEngine
    __all_layout__ = ["LayoutEngine"]
except ImportError:
    __all_layout__ = []

__version__ = "1.0.0"
__all__ = [
    # Core app classes
    "RetroApp", "create_app", "TerminalApp",
    
    # Widgets
    "Widget", "Panel", "Button", "TextInput",
    
    # Terminal control (zero-dependency)
    "TerminalManager", "TerminalControl", 
    "KeyParser", "Keys",
    "Color", "ColorProfile", "get_color_profile", "style_text",
    "LiveDisplay", "create_live_display",
    
    # Layout and styling
    "FlowLayoutEngine", "FlowContainer",
    "StyleSheet", "create_default_stylesheet", "Colors",
    "RetroConfig",
] + __all_layout__