"""
Widget re-exports for backward compatibility
This file imports widgets from the new widget module to maintain compatibility
"""
from ..widget import Widget, Panel, Button, TextInput

__all__ = ['Widget', 'Panel', 'Button', 'TextInput']