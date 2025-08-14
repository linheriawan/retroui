"""
Layout engine for responsive widget positioning with Rich-inspired container system
"""
import re
from typing import List, Tuple, Optional, Union, Dict, Any
from .widgets import Widget, Panel, Button
from ..config.loader import key as get_key, keys
from ..utils.debug import debug_key, debug_layout, debug_widget


class Layout:
    """Main layout manager inspired by Rich Layout system"""
    
    def __init__(self):
        self.containers: List['LayoutContainer'] = []
        self.terminal_width = 80
        self.terminal_height = 24
        self.gap = "0px"
        self.direction = "vertical"
        self.focused_widget = None
        self._focusable_widgets = []
        
    def container(self, widgets: List[Widget], gap="0px", direction="vertical", weight="center center") -> 'LayoutContainer':
        """Create a layout container with widgets"""
        container = LayoutContainer(widgets, gap, direction, weight)
        return container
    
    def arrange(self, containers: List['LayoutContainer'], gap="0px", direction="vertical", config=None):
        """Arrange containers in the layout"""
        self.containers = containers
        self.gap = gap
        self.direction = direction
        
        # Auto-configure widgets if config is provided
        # if config:
        #     self.configure_all_widgets(config)
        
        # Auto-update focusable widgets and set initial focus
        self.update_focusable_widgets()
        if not self.focused_widget and self._focusable_widgets:
            self.set_focus(self._focusable_widgets[0])
    
    def configure_all_widgets(self, config):
        """Automatically configure all widgets in the layout"""
        all_widgets = self.get_all_widgets()
        for widget in all_widgets:
            if hasattr(widget, 'style'):
                widget_type = type(widget).__name__
                config.apply_to_widget(widget, widget_type)
    
    def calculate_layout(self, terminal_width: int = None, terminal_height: int = None):
        """Calculate positions and sizes for all containers and widgets"""
        if terminal_width:
            self.terminal_width = terminal_width
        if terminal_height:
            self.terminal_height = terminal_height
            
        if self.direction == "vertical":
            self._arrange_vertical()
        else:
            self._arrange_horizontal()
        
        # Update focusable widgets after layout calculation
        self.update_focusable_widgets()
    
    def _arrange_vertical(self):
        """Arrange containers vertically"""
        gap_px = self._parse_size(self.gap, self.terminal_height)
        total_gap = gap_px * (len(self.containers) - 1) if len(self.containers) > 1 else 0
        available_height = self.terminal_height - total_gap
        
        # Calculate container heights
        fixed_height = 0
        flexible_containers = []
        
        for container in self.containers:
            if container.height_weight in ["top", "bottom"]:
                container.calculated_height = min(available_height // 4, 6)  # Fixed header/footer height
                fixed_height += container.calculated_height
            else:
                flexible_containers.append(container)
        
        # Distribute remaining height among flexible containers
        remaining_height = available_height - fixed_height
        if flexible_containers:
            height_per_container = remaining_height // len(flexible_containers)
            for container in flexible_containers:
                container.calculated_height = height_per_container
        
        # Position containers
        y_offset = 0
        for container in self.containers:
            container.calculated_x = 0
            container.calculated_y = y_offset
            container.calculated_width = self.terminal_width
            y_offset += container.calculated_height + gap_px
            
            # Calculate widget positions within container
            container.calculate_widget_positions()
    
    def _arrange_horizontal(self):
        """Arrange containers horizontally"""
        gap_px = self._parse_size(self.gap, self.terminal_width)
        total_gap = gap_px * (len(self.containers) - 1) if len(self.containers) > 1 else 0
        available_width = self.terminal_width - total_gap
        
        # Smart width distribution based on content
        x_offset = 0
        for i, container in enumerate(self.containers):
            container.calculated_x = x_offset
            container.calculated_y = 0
            container.calculated_height = self.terminal_height
            
            # Calculate smart width based on container content
            if len(self.containers) == 2:
                # Two containers: sidebar + main pattern
                if i == 0:  # First container (sidebar)
                    # Give sidebar a reasonable fixed width
                    container.calculated_width = min(20, available_width // 4)
                else:  # Second container (main content)
                    # Give remaining width to main content
                    remaining_width = available_width - self.containers[0].calculated_width
                    container.calculated_width = max(10, remaining_width)
            else:
                # Fallback to equal distribution
                width_per_container = available_width // len(self.containers) if self.containers else 0
                container.calculated_width = width_per_container
            
            x_offset += container.calculated_width + gap_px
            container.calculate_widget_positions()
    
    def _parse_size(self, size_str: str, reference: int) -> int:
        """Parse size string to pixels"""
        if size_str.endswith("px"):
            return int(size_str[:-2])
        elif size_str.endswith("%"):
            return int(reference * float(size_str[:-1]) / 100)
        else:
            try:
                return int(size_str)
            except:
                return 0
    
    def get_all_widgets(self) -> List[Widget]:
        """Get all widgets from all containers recursively"""
        widgets = []
        self._collect_widgets_recursive(self.containers, widgets)
        return widgets
    
    def _collect_widgets_recursive(self, containers, widgets):
        """Recursively collect widgets from nested containers"""
        for container in containers:
            for widget in container.widgets:
                if isinstance(widget, LayoutContainer):
                    # Recursively get widgets from nested container
                    self._collect_widgets_recursive([widget], widgets)
                elif hasattr(widget, 'render'):
                    # Only include actual Widget instances
                    widgets.append(widget)
    
    def get_focusable_widgets(self) -> List[Widget]:
        """Get all focusable widgets from the layout"""
        focusable = []
        for widget in self.get_all_widgets():
            widget_type = type(widget).__name__
            widget_focusable = getattr(widget, 'focusable', True)
            widget_scrollable = getattr(widget, 'scrollable', False)
            
            # Debug what we're checking
            debug_layout("focusable_check", widget_type, f"visible={widget.visible}, focusable={widget_focusable}, scrollable={widget_scrollable}, has_handle_key={hasattr(widget, 'handle_key')}")
            
            # Widget must be visible, focusable=True, and have handle_key method  
            if (widget.visible and 
                widget_focusable and 
                hasattr(widget, 'handle_key')):
                debug_layout("adding_focusable", widget_type, f"Added to focus list")
                focusable.append(widget)
            else:
                debug_layout("skipping_widget", widget_type, f"Not focusable")
        
        debug_layout("focusable_widgets_total", "", f"Found {len(focusable)} focusable widgets")
        return focusable
    
    def update_focusable_widgets(self):
        """Update the internal list of focusable widgets"""
        self._focusable_widgets = self.get_focusable_widgets()
        
        # If current focused widget is no longer focusable, clear focus
        if (self.focused_widget and 
            self.focused_widget not in self._focusable_widgets):
            self.focused_widget = None
    
    def set_focus(self, widget: Widget):
        """Set focus to a specific widget"""
        # Remove focus from current widget
        if self.focused_widget:
            self.focused_widget.set_focus(False)
        
        # Set focus to new widget
        self.focused_widget = widget
        if widget:
            widget.set_focus(True)
    
    def next_focus(self):
        """Move focus to the next focusable widget"""
        self.update_focusable_widgets()
        
        if not self._focusable_widgets:
            return
        
        if self.focused_widget in self._focusable_widgets:
            current_index = self._focusable_widgets.index(self.focused_widget)
            next_index = (current_index + 1) % len(self._focusable_widgets)
        else:
            next_index = 0
        
        self.set_focus(self._focusable_widgets[next_index])
    
    def previous_focus(self):
        """Move focus to the previous focusable widget"""
        self.update_focusable_widgets()
        
        if not self._focusable_widgets:
            return
        
        if self.focused_widget in self._focusable_widgets:
            current_index = self._focusable_widgets.index(self.focused_widget)
            prev_index = (current_index - 1) % len(self._focusable_widgets)
        else:
            prev_index = -1
        
        self.set_focus(self._focusable_widgets[prev_index])
    
    def focus_first(self):
        """Focus the first focusable widget"""
        self.update_focusable_widgets()
        if self._focusable_widgets:
            self.set_focus(self._focusable_widgets[0])
    
    def handle_key(self, key: str) -> bool:
        """Handle key input for the layout and widgets"""
        debug_key(key, "Layout.handle_key")
        focused_widget_name = type(self.focused_widget).__name__ if self.focused_widget else 'None'
        debug_layout("handle_key", focused_widget_name, f"key={repr(key)}")
        
        # First, let the focused widget handle the key
        if self.focused_widget and hasattr(self.focused_widget, 'handle_key'):
            debug_layout("trying_focused_widget", focused_widget_name)
            result = self.focused_widget.handle_key(key)
            debug_key(key, f"focused_widget[{focused_widget_name}].handle_key", result)
            if result:
                return True
        
        # If focused widget didn't handle scroll keys, try all scrollable widgets
        scroll_keys = ['up', 'down', 'scroll_up', 'scroll_down', 'pageup', 'pagedown', 'home', 'end']
        if key in scroll_keys:
            debug_layout("scroll_key_detected", "", f"key={repr(key)}")
            scrollable_widgets = self._get_scrollable_widgets()
            debug_layout("found_scrollable_widgets", "", f"count={len(scrollable_widgets)}")
            for widget in scrollable_widgets:
                widget_name = type(widget).__name__
                debug_layout("trying_scrollable_widget", widget_name)
                if hasattr(widget, 'handle_key') and widget.handle_key(key):
                    debug_layout("scrollable_widget_handled", widget_name)
                    return True
        
        # If widget didn't handle it, check for layout navigation keys
        if key == 'tab':  # Tab - next focus
            self.next_focus()
            return True
        elif key == 'shift+tab':  # Shift+Tab - previous focus
            self.previous_focus() 
            return True
        elif key == 'enter':  # Enter - activate focused widget
            if self.focused_widget and hasattr(self.focused_widget, 'on_click'):
                if self.focused_widget.on_click:
                    self.focused_widget.on_click(self.focused_widget)
                return True
        
        return False
    
    def handle_mouse(self, x: int, y: int, event: str) -> bool:
        """Handle mouse events by routing to appropriate widgets"""
        debug_layout("handle_mouse", "", f"event={event}, x={x}, y={y}")
        
        # Find the widget at the mouse position
        all_widgets = self.get_all_widgets()
        for widget in reversed(all_widgets):  # Check top-most widgets first
            if (widget.visible and 
                hasattr(widget, 'handle_mouse') and
                widget.x <= x < widget.x + widget.width and
                widget.y <= y < widget.y + widget.height):
                
                widget_name = type(widget).__name__
                debug_layout("mouse_to_widget", widget_name, f"routing mouse to {widget_name}")
                
                if widget.handle_mouse(x, y, event):
                    debug_layout("mouse_handled", widget_name, f"mouse handled by {widget_name}")
                    return True
        
        debug_layout("mouse_not_handled", "", f"no widget handled mouse at ({x},{y})")
        return False
    
    def _get_scrollable_widgets(self):
        """Get all widgets that can handle scrolling"""
        scrollable = []
        all_widgets = self.get_all_widgets()
        for widget in all_widgets:
            # Check if widget is a Panel with scrollable content
            if (hasattr(widget, 'content') and widget.content and 
                hasattr(widget, 'scroll_offset') and hasattr(widget, 'max_scroll')):
                scrollable.append(widget)
        return scrollable
    
    def start(self, refresh_per_second: float = 10):
        """Start the layout in fullscreen terminal application"""
        from ..layout.renderer import LayoutRenderer
        from ..terminal.app import TerminalApp
        
        # Create renderer and terminal app for fullscreen operation
        renderer = LayoutRenderer(self)
        app = TerminalApp(renderer, refresh_rate=refresh_per_second)
        app.start()
    
    def split(self, *sub_layouts, direction="vertical"):
        """Split this layout into sub-layouts like Rich Layout.split()"""
        containers = []
        for sub_layout in sub_layouts:
            if isinstance(sub_layout, dict):
                # Handle dictionary with size/ratio specification
                size = sub_layout.get('size', None)
                ratio = sub_layout.get('ratio', 1)
                widgets = sub_layout.get('widgets', [])
                weight = "center center"
                
                if size:
                    if size < 10:  # Small size = header/footer
                        weight = "top most" if not containers else "bottom most"
                
                container = LayoutContainer(widgets, direction=direction, weight=weight)
                container._size_spec = size
                container._ratio_spec = ratio
                containers.append(container)
            else:
                # Assume it's a widget or list of widgets
                widgets = sub_layout if isinstance(sub_layout, list) else [sub_layout]
                container = LayoutContainer(widgets, direction=direction, weight="center center")
                containers.append(container)
        
        self.containers = containers
        self.direction = direction
        return self


class LayoutContainer:
    """Container for widgets with layout properties"""
    
    def __init__(self, widgets: List[Widget], gap="0px", direction="vertical", weight="center center"):
        self.widgets = widgets
        self.gap = gap
        self.direction = direction
        self.weight = weight
        
        # Parse weight into alignment properties
        weight_parts = weight.split()
        if len(weight_parts) >= 2:
            self.vertical_weight = weight_parts[0]    # top, center, bottom
            self.horizontal_weight = weight_parts[1]  # left, center, right
            
            # Handle special "most" keyword for fixed height containers
            if weight_parts[1] == "most":
                self.horizontal_weight = "left"  # Default horizontal alignment for "most"
        else:
            self.vertical_weight = "center"
            self.horizontal_weight = "center"
        
        # Special handling for "top most" and "bottom most"
        if "top" in weight and "most" in weight:
            self.height_weight = "top"
        elif "bottom" in weight and "most" in weight:
            self.height_weight = "bottom"
        else:
            self.height_weight = "flexible"
        
        # Calculated positions (set by Layout.calculate_layout)
        self.calculated_x = 0
        self.calculated_y = 0
        self.calculated_width = 0
        self.calculated_height = 0
    
    def calculate_widget_positions(self):
        """Calculate positions for widgets within this container"""
        if not self.widgets:
            return
            
        gap_px = self._parse_size(self.gap, self.calculated_width if self.direction == "horizontal" else self.calculated_height)
        
        if self.direction == "vertical":
            self._arrange_widgets_vertical(gap_px)
        else:
            self._arrange_widgets_horizontal(gap_px)
        
        # Also calculate positions for nested containers
        for widget in self.widgets:
            if isinstance(widget, LayoutContainer):
                widget.calculate_widget_positions()
    
    def _arrange_widgets_vertical(self, gap_px: int):
        """Arrange widgets vertically within container"""
        total_gap = gap_px * (len(self.widgets) - 1) if len(self.widgets) > 1 else 0
        available_height = self.calculated_height - total_gap
        height_per_widget = available_height // len(self.widgets) if self.widgets else 0
        
        y_offset = 0
        for widget in self.widgets:
            if isinstance(widget, LayoutContainer):
                # Handle nested container
                widget.calculated_x = self.calculated_x
                widget.calculated_y = self.calculated_y + y_offset
                widget.calculated_width = self.calculated_width
                widget.calculated_height = min(height_per_widget, self.calculated_height - y_offset)
                y_offset += widget.calculated_height + gap_px
            else:
                # Handle regular widget - constrain to container bounds
                remaining_height = self.calculated_height - y_offset
                widget_height = min(height_per_widget, remaining_height)
                
                # Only set size if widget doesn't have explicit size
                if not hasattr(widget, '_explicit_size') or not widget._explicit_size:
                    widget.height = max(1, widget_height)  # Minimum height of 1
                    widget.width = self.calculated_width  # Always fill container width when not explicit
                
                # Apply horizontal alignment within container bounds
                if self.horizontal_weight == "left":
                    widget.x = self.calculated_x
                elif self.horizontal_weight == "right":
                    widget.x = max(self.calculated_x, self.calculated_x + self.calculated_width - widget.width)
                else:  # center
                    widget.x = self.calculated_x + max(0, (self.calculated_width - widget.width) // 2)
                
                # Constrain position to container bounds
                widget.x = max(self.calculated_x, min(widget.x, self.calculated_x + self.calculated_width - widget.width))
                if widget.x < 0:
                    widget.x = 0
                widget.y = self.calculated_y + y_offset
                
                # Ensure we don't overflow the container
                if widget.y + widget.height > self.calculated_y + self.calculated_height:
                    widget.height = max(1, self.calculated_y + self.calculated_height - widget.y)
                
                y_offset += widget.height + gap_px
    
    def _arrange_widgets_horizontal(self, gap_px: int):
        """Arrange widgets horizontally within container"""
        total_gap = gap_px * (len(self.widgets) - 1) if len(self.widgets) > 1 else 0
        available_width = self.calculated_width - total_gap
        width_per_widget = available_width // len(self.widgets) if self.widgets else 0
        
        x_offset = 0
        for widget in self.widgets:
            if isinstance(widget, LayoutContainer):
                # Handle nested container - constrain to remaining space
                remaining_width = self.calculated_width - x_offset
                widget.calculated_x = self.calculated_x + x_offset
                widget.calculated_y = self.calculated_y
                widget.calculated_width = min(width_per_widget, remaining_width)
                widget.calculated_height = self.calculated_height
                x_offset += widget.calculated_width + gap_px
            else:
                # Handle regular widget - constrain to container bounds
                remaining_width = self.calculated_width - x_offset
                widget_width = min(width_per_widget, remaining_width)
                
                # Only set size if widget doesn't have explicit size
                if not hasattr(widget, '_explicit_size') or not widget._explicit_size:
                    # Respect content-sized width but allow layout height override
                    if not hasattr(widget, '_content_sized_width') or not widget._content_sized_width:
                        widget.width = max(1, widget_width)  # Minimum width of 1
                    widget.height = self.calculated_height  # Always fill container height when not explicit
                
                # Position widget within container bounds - ensure it fits
                widget.x = self.calculated_x + x_offset
                
                # Widget positioning info
                widget_type = type(widget).__name__
                has_content_width = hasattr(widget, '_content_sized_width') and widget._content_sized_width
                
                # Apply vertical alignment within container bounds
                if self.vertical_weight == "top":
                    widget.y = self.calculated_y
                elif self.vertical_weight == "bottom":
                    widget.y = max(self.calculated_y, self.calculated_y + self.calculated_height - widget.height)
                else:  # center
                    # Fix centering calculation to avoid off-by-one positioning issues
                    center_offset = (self.calculated_height - widget.height) // 2
                    widget.y = self.calculated_y + center_offset
                
                # Final safety check - ensure we don't overflow the container
                if widget.x + widget.width > self.calculated_x + self.calculated_width:
                    widget.width = max(1, self.calculated_x + self.calculated_width - widget.x)
                if widget.x < 0:
                    widget.x = 0
                
                # Use widget width for x_offset calculation
                x_offset += widget.width + gap_px
    
    def _parse_size(self, size_str: str, reference: int) -> int:
        """Parse size string to pixels"""
        if size_str.endswith("px"):
            return int(size_str[:-2])
        elif size_str.endswith("%"):
            return int(reference * float(size_str[:-1]) / 100)
        else:
            try:
                return int(size_str)
            except:
                return 0


class LayoutEngine:
    """Legacy layout engine - kept for backward compatibility"""
    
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