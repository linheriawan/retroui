"""
Layout engine for responsive widget positioning
"""
import re
from typing import List, Tuple
from .widgets import Widget


class LayoutEngine:
    """Handles responsive layout with percentage-based positioning"""
    
    def __init__(self, terminal_manager):
        self.terminal = terminal_manager
        self.widgets: List[Widget] = []
    
    def add_widget(self, widget: Widget, x="0", y="0", width="auto", height="auto"):
        """Add widget with flexible positioning"""
        widget._layout_x = x
        widget._layout_y = y  
        widget._layout_width = width
        widget._layout_height = height
        self.widgets.append(widget)
    
    def remove_widget(self, widget: Widget):
        """Remove widget from layout"""
        if widget in self.widgets:
            self.widgets.remove(widget)
    
    def calculate_layout(self):
        """Calculate absolute positions and sizes for all widgets"""
        terminal_width = self.terminal.width
        terminal_height = self.terminal.height
        
        for widget in self.widgets:
            # Calculate X position
            widget.x = self._calculate_dimension(
                widget._layout_x, terminal_width, is_position=True
            )
            
            # Calculate Y position  
            widget.y = self._calculate_dimension(
                widget._layout_y, terminal_height, is_position=True
            )
            
            # Calculate width
            if widget._layout_width == "auto":
                # Keep existing width
                pass
            else:
                widget.width = self._calculate_dimension(
                    widget._layout_width, terminal_width, is_position=False
                )
            
            # Calculate height
            if widget._layout_height == "auto":
                # Keep existing height
                pass
            else:
                widget.height = self._calculate_dimension(
                    widget._layout_height, terminal_height, is_position=False
                )
            
            # Ensure widget stays within terminal bounds
            widget.x = max(0, min(widget.x, terminal_width - widget.width))
            widget.y = max(0, min(widget.y, terminal_height - widget.height))
            widget.width = min(widget.width, terminal_width - widget.x)
            widget.height = min(widget.height, terminal_height - widget.y)
    
    def _calculate_dimension(self, value: str, total: int, is_position: bool) -> int:
        """Calculate absolute dimension from string value"""
        if isinstance(value, int):
            return value
        
        value = str(value).strip()
        
        # Percentage
        if value.endswith('%'):
            percentage = float(value[:-1]) / 100.0
            return int(total * percentage)
        
        # Pixel values
        if value.endswith('px'):
            return int(value[:-2])
        
        # Center positioning
        if value == "center" and is_position:
            return total // 2
        
        # Try to parse as integer
        try:
            return int(value)
        except ValueError:
            return 0 if is_position else 10  # Default size
    
    def render_all(self):
        """Render all widgets to terminal"""
        self.terminal.clear_screen()
        
        # Sort widgets by z-order (render background widgets first)
        sorted_widgets = sorted(self.widgets, key=lambda w: getattr(w, 'z_index', 0))
        
        for widget in sorted_widgets:
            if widget.visible:
                lines = widget.render(self.terminal)
                self._render_widget_lines(widget, lines)
    
    def _render_widget_lines(self, widget: Widget, lines: List[str]):
        """Render widget lines to terminal at widget position"""
        for i, line in enumerate(lines):
            if widget.y + i < self.terminal.height and widget.y + i >= 0:
                # Trim line to fit within terminal width
                if widget.x >= 0:
                    display_line = line[:self.terminal.width - widget.x]
                    if display_line:
                        self.terminal.write_at(widget.y + i + 1, widget.x + 1, display_line)
    
    def find_widget_at(self, x: int, y: int) -> Widget:
        """Find topmost widget at given coordinates"""
        # Check in reverse order (topmost first)
        for widget in reversed(self.widgets):
            if widget.visible and widget.contains_point(x, y):
                return widget
        return None
    
    def get_focusable_widgets(self) -> List[Widget]:
        """Get list of widgets that can receive focus"""
        focusable = []
        for widget in self.widgets:
            if widget.visible and hasattr(widget, 'handle_key'):
                focusable.append(widget)
        return focusable