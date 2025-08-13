"""
Button widget for RetroShell
"""
from typing import List, Optional, Callable
from .widget import Widget
from ..styles import StyledWidget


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
        
        # Mark as having explicit size
        self._explicit_size = True
        
        # Rich/Textual-inspired default styling
        self.style.update({
            'fg_color': '30',      # Black text (more readable)
            'bg_color': '47',      # Light gray background
            'border_color': '37',  # White border
            'focus_color': '46;30',   # Cyan background with black text (focused)
            'press_color': '42;30',   # Green background with black text (pressed)
            'hover_color': '100;30',  # Dark gray background (hover)
        })
    
    def render(self) -> List[str]:
        """Render button with Textual-style clean appearance"""
        if not self.visible:
            return []
        
        # Textual-style colors based on state
        if self.pressed:
            # Active/pressed state - darker background
            bg_color = '100'      # Dark gray
            fg_color = '97'       # Bright white 
            top_border = '90'     # Even darker gray (pressed effect)
            bottom_border = '107' # Light gray
        elif self.focused:
            # Focused state - highlighted
            bg_color = '44'       # Blue
            fg_color = '97'       # Bright white
            top_border = '104'    # Light blue  
            bottom_border = '34'  # Dark blue
        else:
            # Normal state - clean gray
            bg_color = '47'       # Light gray
            fg_color = '30'       # Black
            top_border = '107'    # Very light gray
            bottom_border = '90'  # Dark gray
        
        lines = []
        
        # Textual-style: height is usually 3 lines
        for i in range(self.height):
            if i == 0:
                # Top border line - full width colored line (Textual's border-top)
                line = f"\033[{top_border}m{' ' * self.width}\033[0m"
            elif i == self.height - 1:
                # Bottom border line - full width colored line (Textual's border-bottom)  
                line = f"\033[{bottom_border}m{' ' * self.width}\033[0m"
            else:
                # Content line - center the text in the button
                padding = (self.width - len(self.text)) // 2
                left_pad = " " * padding
                right_pad = " " * (self.width - len(self.text) - padding)
                
                # Full button line with background color
                content = left_pad + self.text + right_pad
                line = f"\033[{bg_color};{fg_color}m{content}\033[0m"
            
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