"""
TextInput widget for RetroShell
"""
from typing import List
from .widget import Widget


class TextInput(Widget):
    """Text input widget"""
    
    def __init__(self, placeholder="", max_length=100, **kwargs):
        super().__init__(**kwargs)
        self.text = ""
        self.placeholder = placeholder
        self.max_length = max_length
        self.cursor_pos = 0
        
        # Mark as having explicit size if width/height were provided
        if 'width' in kwargs or 'height' in kwargs:
            self._explicit_size = True
    
    def render(self) -> List[str]:
        """Render text input"""
        if not self.visible:
            return []
        
        lines = []
        
        # Display text or placeholder
        display_text = self.text if self.text else self.placeholder
        
        # Top border
        lines.append("┌" + "─" * (self.width - 2) + "┐")
        
        # Text content
        content = display_text[:self.width - 2]  # Fit within borders
        if self.focused and len(content) < self.width - 2:
            # Add cursor
            content = content[:self.cursor_pos] + "█" + content[self.cursor_pos:]
        
        content = content.ljust(self.width - 2)  # Pad with spaces
        lines.append("│" + content + "│")
        
        # Bottom border
        lines.append("└" + "─" * (self.width - 2) + "┘")
        
        return lines
    
    def handle_key(self, key: str) -> bool:
        """Handle text input"""
        if not self.focused:
            return False
        
        if key == '\x7f':  # Backspace
            if self.cursor_pos > 0:
                self.text = self.text[:self.cursor_pos - 1] + self.text[self.cursor_pos:]
                self.cursor_pos -= 1
            return True
        elif key == '\033[C':  # Right arrow
            if self.cursor_pos < len(self.text):
                self.cursor_pos += 1
            return True
        elif key == '\033[D':  # Left arrow
            if self.cursor_pos > 0:
                self.cursor_pos -= 1
            return True
        elif len(key) == 1 and ord(key) >= 32:  # Printable character
            if len(self.text) < self.max_length:
                self.text = self.text[:self.cursor_pos] + key + self.text[self.cursor_pos:]
                self.cursor_pos += 1
            return True
        
        return False