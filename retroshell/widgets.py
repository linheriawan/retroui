"""
Core widget system for RetroShell
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Callable, Any
from .styles import StyledWidget


class Widget(ABC):
    """Base widget class"""
    
    def __init__(self, x=0, y=0, width=10, height=3, visible=True, 
                 widget_class=None, widget_id=None, **kwargs):
        self.x = x  # Absolute position
        self.y = y
        self.width = width
        self.height = height
        self.visible = visible
        self.focused = False
        self.parent = None
        self.children: List['Widget'] = []
        self.widget_class = widget_class
        self.widget_id = widget_id
        self.style = {
            'fg_color': '37',  # White
            'bg_color': '40',  # Black
            'border_color': '32',  # Green
            'focus_color': '33',  # Yellow
        }
    
    def add_child(self, widget: 'Widget'):
        """Add a child widget"""
        widget.parent = self
        self.children.append(widget)
    
    def remove_child(self, widget: 'Widget'):
        """Remove a child widget"""
        if widget in self.children:
            widget.parent = None
            self.children.remove(widget)
    
    @abstractmethod
    def render(self) -> List[str]:
        """Render widget to list of strings"""
        pass
    
    def handle_key(self, key: str) -> bool:
        """Handle keyboard input. Return True if handled."""
        return False
    
    def handle_mouse(self, x: int, y: int, button: str) -> bool:
        """Handle mouse input. Return True if handled."""
        return False
    
    def contains_point(self, x: int, y: int) -> bool:
        """Check if point is within widget bounds"""
        return (self.x <= x < self.x + self.width and 
                self.y <= y < self.y + self.height)
    
    def set_focus(self, focused: bool):
        """Set focus state"""
        self.focused = focused
        for child in self.children:
            if child != self:
                child.set_focus(False)


class Panel(Widget):
    """Container widget with border"""
    
    def __init__(self, x=0, y=0, width=20, height=10, title="", border=True, content=None, **kwargs):
        super().__init__(x, y, width, height, **kwargs)
        self.title = title
        self.border = border
        self.content = content or []  # List of strings for panel content
        self.content_x = x + (1 if border else 0)
        self.content_y = y + (1 if border else 0)
        self.content_width = width - (2 if border else 0)
        self.content_height = height - (2 if border else 0)
    
    def render(self) -> List[str]:
        """Render panel with solid background strategy like button"""
        if not self.visible:
            return []
        
        # Get colors from style
        border_color = self.style.get('border_color', '36')
        bg_color = self.style.get('bg_color', '40')
        fg_color = self.style.get('fg_color', '37')
        
        lines = []
        
        # Build panel line by line with solid background (like button)
        for i in range(self.height):
            if self.border:
                if i == 0:
                    # Top border with title and background
                    if self.title:
                        title_text = f"┤ {self.title} ├"
                        total_border_width = self.width - 2  # Width between corners
                        
                        if len(title_text) <= total_border_width:
                            # Title fits, add dashes before it
                            remaining_width = total_border_width - len(title_text)
                            line = f"\033[{border_color}m┌{'─' * remaining_width}{title_text}┐\033[0m"
                        else:
                            # Title too long, truncate it
                            max_title_len = total_border_width - 4  # Leave space for ┤ ├
                            truncated_title = self.title[:max_title_len]
                            title_text = f"┤ {truncated_title} ├"
                            remaining_width = max(0, total_border_width - len(title_text))
                            line = f"\033[{border_color}m┌{'─' * remaining_width}{title_text}┐\033[0m"
                    else:
                        line = f"\033[{border_color}m┌{'─' * (self.width - 2)}┐\033[0m"
                elif i == self.height - 1:
                    # Bottom border - no background, just border color
                    line = f"\033[{border_color}m└{'─' * (self.width - 2)}┘\033[0m"
                else:
                    # Middle lines - side borders with full background fill
                    content_width = self.width - 2  # Space between borders
                    bg_content = " " * content_width
                    line = (f"\033[{border_color}m│\033[0m"
                           f"\033[{bg_color}m{bg_content}\033[0m"
                           f"\033[{border_color}m│\033[0m")
            else:
                # No border, just solid background
                bg_content = " " * self.width
                line = f"\033[{bg_color}m{bg_content}\033[0m"
            
            lines.append(line)
        
        return lines


class Button(StyledWidget, Widget):
    """Clickable button widget with CSS-like styling"""
    
    def __init__(self, text="Button", on_click=None, border_style="double", 
                 widget_class=None, widget_id=None, **kwargs):
        # Auto-size button to fit text
        width = len(text) + 4  # 2 spaces padding on each side
        height = 3
        super().__init__(width=width, height=height, 
                        widget_class=widget_class, widget_id=widget_id, **kwargs)
        self.text = text
        self.on_click = on_click
        self.pressed = False
        self.border_style = border_style  # "single", "double", "thick"
        
        # Default style options (can be overridden by stylesheet)
        self.style.update({
            'fg_color': '37',      # White text
            'bg_color': '44',      # Blue background
            'border_color': '36',  # Cyan border
            'focus_color': '43',   # Yellow background when focused
            'press_color': '41',   # Red background when pressed
        })
    
    def render(self) -> List[str]:
        """Render button with solid background box strategy"""
        if not self.visible:
            return []
        
        # Choose colors based on state
        if self.pressed:
            bg_color = self.style.get('press_color', '41')
            fg_color = '37'  # White text
        elif self.focused:
            bg_color = self.style.get('focus_color', '43')
            fg_color = '30'  # Black text on yellow
        else:
            bg_color = self.style.get('bg_color', '44')
            fg_color = self.style.get('fg_color', '37')
        
        border_color = self.style.get('border_color', '36')
        
        # Choose border characters based on style
        if self.border_style == "double":
            top_left, top_right = "╔", "╗"
            bottom_left, bottom_right = "╚", "╝"
            horizontal, vertical = "═", "║"
        elif self.border_style == "thick":
            top_left, top_right = "┏", "┓"
            bottom_left, bottom_right = "┗", "┛"
            horizontal, vertical = "━", "┃"
        else:  # single
            top_left, top_right = "┌", "┐"
            bottom_left, bottom_right = "└", "┘"
            horizontal, vertical = "─", "│"
        
        lines = []
        
        # Build button line by line with solid background
        for i in range(self.height):
            if i == 0:
                # Top border - no background, just border color
                line = f"\033[{border_color}m{top_left}{horizontal * (self.width - 2)}{top_right}\033[0m"
            elif i == self.height - 1:
                # Bottom border - no background, just border color  
                line = f"\033[{border_color}m{bottom_left}{horizontal * (self.width - 2)}{bottom_right}\033[0m"
            else:
                # Middle lines
                content_width = self.width - 2  # Account for borders
                text_line = (self.height - 2) // 2 + 1  # Which line to put text on (1-indexed)
                
                if i == text_line:
                    # Line with text - create full content with background color
                    padding = (content_width - len(self.text)) // 2
                    left_pad = " " * padding
                    right_pad = " " * (content_width - len(self.text) - padding)
                    
                    # Full content with text in middle, all with same background
                    full_content = left_pad + self.text + right_pad
                    
                    # Build the line: border + full bg content + border
                    # Keep background color consistent throughout
                    line = (f"\033[{border_color}m{vertical}"
                           f"\033[{bg_color};{fg_color}m{full_content}"
                           f"\033[{border_color}m{vertical}\033[0m")
                else:
                    # Empty line filled with background
                    bg_content = " " * content_width
                    line = (f"\033[{border_color}m{vertical}"
                           f"\033[{bg_color}m{bg_content}"
                           f"\033[{border_color}m{vertical}\033[0m")
            
            lines.append(line)
        
        return lines
    
    def handle_key(self, key: str) -> bool:
        """Handle key press"""
        if key in ('\r', '\n', ' '):  # Enter or Space
            self.pressed = True
            if self.on_click:
                self.on_click(self)
            return True
        return False
    
    def handle_mouse(self, x: int, y: int, button: str) -> bool:
        """Handle mouse click"""
        if self.contains_point(x, y) and button == 'left':
            self.pressed = True
            if self.on_click:
                self.on_click(self)
            return True
        return False


class TextInput(Widget):
    """Text input widget"""
    
    def __init__(self, placeholder="", max_length=100, **kwargs):
        super().__init__(**kwargs)
        self.text = ""
        self.placeholder = placeholder
        self.max_length = max_length
        self.cursor_pos = 0
    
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