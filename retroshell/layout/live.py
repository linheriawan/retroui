"""
Live layout display system inspired by Rich's Live
Provides fullscreen rendering with automatic refresh and resize handling
"""
from ..terminal.app import TerminalApp
from .renderer import LayoutRenderer


class Live:
    """Live layout display system like Rich's Live"""
    
    def __init__(self, layout, refresh_per_second: float = 10, key_handler=None):
        self.layout = layout
        self.refresh_per_second = refresh_per_second
        self.key_handler = key_handler
        
        # Create renderer and terminal app
        self.renderer = LayoutRenderer(layout)
        self.terminal_app = TerminalApp(
            layout_renderer=self.renderer,
            key_handler=key_handler,
            refresh_rate=refresh_per_second
        )
    
    def start(self):
        """Start the live display"""
        self.terminal_app.start()
    
    def stop(self):
        """Stop the live display"""
        self.terminal_app.stop()
    
    def refresh(self):
        """Force a refresh"""
        self.terminal_app.refresh()
    
    def update(self, layout=None):
        """Update the layout content"""
        if layout:
            self.layout = layout
            self.renderer.layout = layout
        self.refresh()
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.stop()