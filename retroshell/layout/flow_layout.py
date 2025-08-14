"""
Flow-based layout system similar to HTML div elements
"""
from typing import List, Optional
from .widgets import Widget


class FlowContainer:
    """Container that arranges widgets in flow layout"""
    
    def __init__(self, direction="vertical", gap=1, padding=0):
        self.direction = direction  # "vertical" or "horizontal"
        self.gap = gap  # Space between widgets
        self.padding = padding  # Space around container edges
        self.widgets: List[Widget] = []
        self.x = 0
        self.y = 0
        self.width = 0
        self.height = 0
    
    def add_widget(self, widget: Widget):
        """Add widget to flow container"""
        self.widgets.append(widget)
    
    def remove_widget(self, widget: Widget):
        """Remove widget from flow container"""
        if widget in self.widgets:
            self.widgets.remove(widget)
    
    def calculate_positions(self, container_x: int, container_y: int, 
                          container_width: int, container_height: int):
        """Calculate positions for all widgets in flow"""
        self.x = container_x
        self.y = container_y
        self.width = container_width
        self.height = container_height
        
        if not self.widgets:
            return
        
        # Starting position with padding
        current_x = container_x + self.padding
        current_y = container_y + self.padding
        
        # Available space minus padding
        available_width = container_width - (2 * self.padding)
        available_height = container_height - (2 * self.padding)
        
        for i, widget in enumerate(self.widgets):
            if not widget.visible:
                continue
            
            # Position widget
            widget.x = current_x
            widget.y = current_y
            
            # Handle percentage-based sizing
            flow_width = getattr(widget, '_flow_width', None)
            flow_height = getattr(widget, '_flow_height', None)
            
            widget_width = self._calculate_dimension(
                flow_width if flow_width is not None else widget.width, 
                available_width
            )
            widget_height = self._calculate_dimension(
                flow_height if flow_height is not None else widget.height, 
                available_height
            )
            
            # Ensure widget fits within container
            if self.direction == "vertical":
                widget.width = min(widget_width, available_width)
                widget.height = min(widget_height, available_height - (current_y - container_y - self.padding))
                
                # Move to next position
                current_y += widget.height + (self.gap if i < len(self.widgets) - 1 else 0)
            
            else:  # horizontal
                widget.width = min(widget_width, available_width - (current_x - container_x - self.padding))
                widget.height = min(widget_height, available_height)
                
                # Move to next position
                current_x += widget.width + (self.gap if i < len(self.widgets) - 1 else 0)
    
    def _calculate_dimension(self, value, total: int) -> int:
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
        
        # Try to parse as integer
        try:
            return int(value)
        except ValueError:
            return 10  # Default size


class FlowLayoutEngine:
    """Enhanced layout engine with flow-based positioning"""
    
    def __init__(self, terminal_manager):
        self.terminal = terminal_manager
        self.root_container = FlowContainer()
        self.containers: List[FlowContainer] = [self.root_container]
    
    def create_container(self, direction="vertical", gap=1, padding=0) -> FlowContainer:
        """Create a new flow container"""
        container = FlowContainer(direction, gap, padding)
        self.containers.append(container)
        return container
    
    def add_widget(self, widget: Widget, container: Optional[FlowContainer] = None, 
                   width=None, height=None):
        """Add widget to container (or root if none specified)"""
        if container is None:
            container = self.root_container
        
        # Store flow-specific sizing
        if width is not None:
            widget._flow_width = width
        if height is not None:
            widget._flow_height = height
            
        container.add_widget(widget)
    
    def calculate_layout(self):
        """Calculate positions for all containers and widgets"""
        terminal_width = self.terminal.width
        terminal_height = self.terminal.height
        
        # Calculate root container layout
        self.root_container.calculate_positions(0, 0, terminal_width, terminal_height)
        
        # Calculate nested container layouts
        for container in self.containers[1:]:  # Skip root container
            # Position container in flow if it doesn't have manual positioning
            if not hasattr(container, '_positioned'):
                # Find next available position in main flow
                if self.root_container.widgets:
                    last_widget = self.root_container.widgets[-1]
                    container.x = 0
                    container.y = last_widget.y + last_widget.height + self.root_container.gap
                else:
                    container.x = self.root_container.padding
                    container.y = self.root_container.padding
                
                container.width = terminal_width - (2 * self.root_container.padding)
                container.height = max(5, sum(w.height for w in container.widgets) + 
                                     (len(container.widgets) - 1) * container.gap + 2 * container.padding)
                container._positioned = True
            
            # Calculate positions within the container
            container.calculate_positions(
                container.x, container.y, container.width, container.height
            )
    
    def get_all_widgets(self) -> List[Widget]:
        """Get all widgets from all containers"""
        all_widgets = []
        for container in self.containers:
            all_widgets.extend(container.widgets)
        return all_widgets
    
    def render_all(self):
        """Render all widgets to terminal"""
        self.terminal.clear_screen()
        
        all_widgets = self.get_all_widgets()
        # Sort widgets by z-order if needed
        sorted_widgets = sorted(all_widgets, key=lambda w: getattr(w, 'z_index', 0))
        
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
    
    def find_widget_at(self, x: int, y: int) -> Optional[Widget]:
        """Find topmost widget at given coordinates"""
        all_widgets = self.get_all_widgets()
        for widget in reversed(all_widgets):
            if widget.visible and widget.contains_point(x, y):
                return widget
        return None
    
    def get_focusable_widgets(self) -> List[Widget]:
        """Get list of widgets that can receive focus"""
        all_widgets = self.get_all_widgets()
        focusable = []
        for widget in all_widgets:
            # Widget must be visible, focusable=True, and have handle_key method  
            if (widget.visible and 
                getattr(widget, 'focusable', True) and 
                hasattr(widget, 'handle_key')):
                focusable.append(widget)
        return focusable
    
    def render_to_lines(self) -> List[str]:
        """Render all widgets to a list of strings for display"""
        # Initialize screen buffer
        terminal_width = getattr(self.terminal, 'width', 80)
        terminal_height = getattr(self.terminal, 'height', 24)
        
        lines = [' ' * terminal_width for _ in range(terminal_height)]
        
        # Get all widgets and sort by z-order
        all_widgets = self.get_all_widgets()
        sorted_widgets = sorted(all_widgets, key=lambda w: getattr(w, 'z_index', 0))
        
        # Render each widget to the buffer
        for widget in sorted_widgets:
            if not getattr(widget, 'visible', True):
                continue
                
            # Get widget content
            try:
                widget_lines = widget.render()
            except TypeError:
                # Some widgets might expect terminal parameter
                widget_lines = widget.render()
            
            # Position widget lines in the screen buffer
            for line_idx, line in enumerate(widget_lines):
                y_pos = widget.y + line_idx
                
                # Check bounds
                if 0 <= y_pos < terminal_height:
                    x_pos = widget.x
                    if x_pos >= 0:
                        # Insert line into screen buffer
                        screen_line = list(lines[y_pos])
                        
                        # Copy widget line character by character
                        for char_idx, char in enumerate(line):
                            screen_x = x_pos + char_idx
                            if screen_x < terminal_width:
                                screen_line[screen_x] = char
                        
                        lines[y_pos] = ''.join(screen_line)
        
        return lines
    
    def remove_widget(self, widget: Widget):
        """Remove widget from all containers"""
        for container in self.containers:
            container.remove_widget(widget)