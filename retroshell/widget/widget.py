"""
Base Widget class for RetroShell
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Callable, Any


class Widget(ABC):
    """Base widget class"""
    
    def __init__(self, x=0, y=0, width=10, height=3, visible=True, 
                 widget_class=None, widget_id=None, focusable=True, **kwargs):
        self.x = x  # Absolute position
        self.y = y
        self.width = width
        self.height = height
        self.visible = visible
        self.focused = False
        self.focusable = focusable  # Control if widget can receive focus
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
    
    @staticmethod
    def text(content: str, size="12pt", color="white", style="regular"):
        """Create a text widget (Panel with text content)"""
        from .panel import Panel
        from ..utils.display import get_text_width, get_max_line_width
        
        # Split content into lines and calculate dimensions
        lines = content.strip().split('\n')
        # Calculate width as max display width of all lines
        max_width = get_max_line_width([line.strip() for line in lines]) if lines else 1
        # Height is number of lines
        height = len(lines)
        
        # Calculate display width for content sizing
        
        panel = Panel(x=0, y=0, width=max_width, height=height, border=False, visible=True, focusable=False)
        panel.content = lines
        
        # Mark as content-sized - layout should respect width but can override height
        panel._explicit_size = False
        panel._content_sized_width = True  # Layout should respect this width
        
        # Use layout background by default (will be set by layout/config)
        # Only apply foreground color based on parameters
        if color == "white":
            panel.style['fg_color'] = '97'
        elif color == "black":
            panel.style['fg_color'] = '30'
        elif color == "red":
            panel.style['fg_color'] = '31'
        elif color == "green":
            panel.style['fg_color'] = '32'
        elif color == "blue":
            panel.style['fg_color'] = '34'
        
        # Don't set bg_color - let it inherit from layout/config
        
        return panel
    
    @staticmethod
    def button(label: str, color=None):
        """Create a button widget with color configuration"""
        from .button import Button
        
        button = Button(text=label, visible=True)
        
        if color:
            if isinstance(color, dict):
                # Handle color dictionary with normal/selected states
                if 'normal' in color:
                    normal_color = color['normal']
                    if 'bg' in normal_color:
                        if normal_color['bg'] == "dark-green":
                            button.style['bg_color'] = '22'  # Dark green
                        elif normal_color['bg'] == "blue":
                            button.style['bg_color'] = '44'  # Blue
                    if 'tx' in normal_color:
                        if normal_color['tx'] == "white":
                            button.style['fg_color'] = '97'
                        elif normal_color['tx'] == "gray":
                            button.style['fg_color'] = '90'
                
                if 'selected' in color:
                    selected_color = color['selected']
                    if 'bg' in selected_color:
                        if selected_color['bg'] == "blue":
                            button.style['focus_color'] = '44;97'  # Blue bg, white text
        
        return button
    
    @staticmethod
    def container(content=None, scrollable=False, title="", **kwargs):
        """Create a container widget (Panel) with optional scrolling"""
        from .panel import Panel
        
        # Ensure focusable is set correctly based on scrollable
        if 'focusable' not in kwargs:
            kwargs['focusable'] = scrollable
        
        # Debug logging for container creation
        try:
            from ..utils.debug import debug_widget
            debug_widget("Widget", "container", f"Creating container: scrollable={scrollable}, focusable={kwargs['focusable']}")
        except:
            pass
        
        # Create panel with scrollable option
        panel = Panel(content=content, scrollable=scrollable, title=title, **kwargs)
        
        return panel
    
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
    
    def get_display_width(self):
        """Get the actual display width of the widget (may differ from width for emoji content)"""
        # Default implementation returns the width property
        # Override in subclasses that need special width calculation
        return self.width