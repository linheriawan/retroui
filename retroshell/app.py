"""
Main RetroApp class - Zero-dependency terminal UI application
"""
import sys
import signal
import time
from typing import Optional, Callable, List

from .terminal_manager import TerminalManager, TerminalApp
from .flow_layout import FlowLayoutEngine, FlowContainer
from .widgets import Widget
from .styles import StyleSheet, create_default_stylesheet
from .config import RetroConfig


class RetroApp(TerminalApp):
    """Main application class for retro terminal UI with zero dependencies"""
    
    def __init__(self, config: Optional[RetroConfig] = None, use_flow_layout=True,
                 stylesheet: Optional[StyleSheet] = None):
        super().__init__()
        
        # Configuration
        self.config = config or RetroConfig()
        self.use_flow_layout = use_flow_layout
        
        # Layout system
        if use_flow_layout:
            self.layout = FlowLayoutEngine(self.terminal)
            self.main_container = self.layout.root_container
            
            # Apply layout config
            layout_config = self.config.get_layout_config()
            self.main_container.direction = layout_config.get('direction', 'vertical')
            self.main_container.gap = layout_config.get('gap', 1)
            self.main_container.padding = layout_config.get('padding', 2)
        else:
            # Use simple absolute positioning for now
            self.widgets = []
            self.main_container = None
        
        self.focused_widget: Optional[Widget] = None
        
        # Setup stylesheet
        self.stylesheet = stylesheet or create_default_stylesheet()
        theme_name = self.config.get('theme.name')
        if theme_name and theme_name != 'default':
            try:
                self.stylesheet.set_theme(theme_name)
            except ValueError:
                pass  # Theme not found, use default
        
        # Event callbacks
        self.on_key_press: Optional[Callable[[str], bool]] = None
        self.on_resize: Optional[Callable[[int, int], None]] = None
        self.on_exit: Optional[Callable[[], None]] = None
    
    def add_widget(self, widget: Widget, container: Optional[FlowContainer] = None, 
                   x="0", y="0", width=None, height=None):
        """Add a widget to the application"""
        # Apply configuration to widget
        widget_type = widget.__class__.__name__
        self.config.apply_to_widget(widget, widget_type)
        
        # Apply stylesheet if widget supports it
        if hasattr(widget, 'set_stylesheet'):
            widget.set_stylesheet(self.stylesheet)
        
        if self.use_flow_layout:
            self.layout.add_widget(widget, container, width, height)
        else:
            # Simple absolute positioning
            widget.x = int(x) if isinstance(x, str) and x.isdigit() else 0
            widget.y = int(y) if isinstance(y, str) and y.isdigit() else len(self.widgets) * 3
            if width:
                widget.width = int(width) if isinstance(width, str) and width.isdigit() else 20
            if height:
                widget.height = int(height) if isinstance(height, str) and height.isdigit() else 3
            self.widgets.append(widget)
        
        # Set focus to first focusable widget if none focused
        if self.focused_widget is None and hasattr(widget, 'handle_key'):
            self.set_focus(widget)
    
    def remove_widget(self, widget: Widget):
        """Remove a widget from the application"""
        if widget == self.focused_widget:
            self.focused_widget = None
        
        if self.use_flow_layout:
            self.layout.remove_widget(widget)
        else:
            if widget in self.widgets:
                self.widgets.remove(widget)
    
    def set_focus(self, widget: Optional[Widget]):
        """Set focus to a specific widget"""
        if self.focused_widget:
            self.focused_widget.set_focus(False)
        
        self.focused_widget = widget
        if widget:
            widget.set_focus(True)
    
    def create_container(self, direction="vertical", gap=1, padding=0) -> FlowContainer:
        """Create a new flow container (only works with flow layout)"""
        if not self.use_flow_layout:
            raise ValueError("create_container only works with flow layout enabled")
        return self.layout.create_container(direction, gap, padding)
    
    def next_focus(self):
        """Move focus to next focusable widget"""
        if self.use_flow_layout:
            focusable = self.layout.get_focusable_widgets()
        else:
            focusable = [w for w in self.widgets if hasattr(w, 'handle_key')]
        
        if not focusable:
            return
        
        if self.focused_widget in focusable:
            current_index = focusable.index(self.focused_widget)
            next_index = (current_index + 1) % len(focusable)
        else:
            next_index = 0
        
        self.set_focus(focusable[next_index])
    
    def previous_focus(self):
        """Move focus to previous focusable widget"""
        if self.use_flow_layout:
            focusable = self.layout.get_focusable_widgets()
        else:
            focusable = [w for w in self.widgets if hasattr(w, 'handle_key')]
        
        if not focusable:
            return
        
        if self.focused_widget in focusable:
            current_index = focusable.index(self.focused_widget)
            prev_index = (current_index - 1) % len(focusable)
        else:
            prev_index = -1
        
        self.set_focus(focusable[prev_index])
    
    def render(self) -> List[str]:
        """Render the application content"""
        # Update terminal dimensions
        self.terminal.detect_size_changes()
        
        if self.use_flow_layout:
            # Use flow layout rendering
            self.layout.calculate_layout()
            return self.layout.render_to_lines()
        else:
            # Simple absolute positioning rendering
            lines = [' ' * self.terminal.width for _ in range(self.terminal.height)]
            
            for widget in self.widgets:
                if hasattr(widget, 'visible') and not widget.visible:
                    continue
                
                widget_lines = widget.render()
                for i, line in enumerate(widget_lines):
                    y_pos = widget.y + i
                    if 0 <= y_pos < self.terminal.height:
                        x_pos = widget.x
                        if 0 <= x_pos < self.terminal.width:
                            # Insert widget line into screen line
                            styled_line = self.terminal.style_text(
                                line,
                                fg_color=getattr(widget, 'fg_color', None),
                                bg_color=getattr(widget, 'bg_color', None)
                            )
                            
                            # Replace characters in the line
                            line_chars = list(lines[y_pos])
                            for j, char in enumerate(styled_line[:self.terminal.width - x_pos]):
                                if x_pos + j < len(line_chars):
                                    line_chars[x_pos + j] = char
                            lines[y_pos] = ''.join(line_chars)
            
            return lines
    
    def handle_key(self, key: str) -> bool:
        """Handle keyboard input"""
        # Global key handlers
        if key == '\x03':  # Ctrl+C
            self.quit()
            return True
        elif key == 'tab':  # Tab - cycle focus
            self.next_focus()
            return True
        elif key == 'shift+tab':  # Shift+Tab - reverse cycle focus  
            self.previous_focus()
            return True
        elif key == 'escape':  # Escape
            if self.focused_widget:
                self.set_focus(None)
            return True
        
        # Let custom key handler try first
        if self.on_key_press and self.on_key_press(key):
            return True
        
        # Pass to focused widget
        if self.focused_widget and hasattr(self.focused_widget, 'handle_key'):
            return self.focused_widget.handle_key(key)
        
        return False
    
    def handle_resize(self, width: int, height: int):
        """Handle terminal resize"""
        if self.on_resize:
            self.on_resize(width, height)
        
        # Recalculate layout if using flow layout
        if self.use_flow_layout:
            self.layout.calculate_layout()
    
    def redraw(self):
        """Force a complete redraw"""
        if self.terminal.live_display:
            content = self.render()
            self.terminal.live_display.set_content(content)
    
    def get_widget_at(self, x: int, y: int) -> Optional[Widget]:
        """Get widget at screen coordinates"""
        if self.use_flow_layout:
            return self.layout.find_widget_at(x, y)
        else:
            # Simple check for absolute positioned widgets
            for widget in reversed(self.widgets):  # Check top-most first
                if (widget.x <= x < widget.x + getattr(widget, 'width', 1) and
                    widget.y <= y < widget.y + getattr(widget, 'height', 1)):
                    return widget
        return None
    
    def quit(self):
        """Exit the application"""
        if self.on_exit:
            self.on_exit()
        super().quit()


# Convenience function for quick apps
def create_app(config: Optional[RetroConfig] = None, use_flow_layout=True) -> RetroApp:
    """Create a new RetroApp instance"""
    return RetroApp(config=config, use_flow_layout=use_flow_layout)