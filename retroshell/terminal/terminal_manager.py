"""
Unified terminal manager combining all zero-dependency terminal control systems
Provides complete terminal management without external dependencies.
"""
import os
import sys
import termios
import tty
import select
import signal
from contextlib import contextmanager
from typing import Optional, Callable, Any, List

from .terminal_control import TerminalControl, enter_alt_screen, exit_alt_screen, hide_cursor, show_cursor
from .key_parser import KeyParser
from .live_display import LiveDisplay
from ..config.loader import get_color_profile


class TerminalManager:
    """Unified terminal manager with zero dependencies"""
    
    def __init__(self):
        self.key_parser = KeyParser()
        self.color_profile = get_color_profile()
        self.live_display: Optional[LiveDisplay] = None
        
        # Terminal state
        self.width = 80
        self.height = 24
        self.original_settings: Optional[Any] = None
        self._in_alt_screen = False
        self._cursor_hidden = False
        
        # Callbacks
        self.on_key_press: Optional[Callable[[str], bool]] = None
        self.on_resize: Optional[Callable[[int, int], None]] = None
        
        self._update_size()
    
    def _update_size(self):
        """Update terminal dimensions"""
        try:
            size = os.get_terminal_size()
            old_width, old_height = self.width, self.height
            self.width = size.columns
            self.height = size.lines
            
            # Trigger resize callback if size changed
            if (self.width != old_width or self.height != old_height) and self.on_resize:
                self.on_resize(self.width, self.height)
        except OSError:
            pass
    
    @contextmanager
    def raw_mode(self):
        """Context manager for raw terminal mode"""
        if not sys.stdin.isatty():
            yield
            return
        
        try:
            # Save original terminal settings
            self.original_settings = termios.tcgetattr(sys.stdin.fileno())
            
            # Set raw mode
            tty.setraw(sys.stdin.fileno())
            
            yield
            
        finally:
            # Restore original settings
            if self.original_settings:
                termios.tcsetattr(
                    sys.stdin.fileno(), 
                    termios.TCSADRAIN, 
                    self.original_settings
                )
                self.original_settings = None
    
    @contextmanager
    def alternate_screen(self):
        """Context manager for alternate screen buffer"""
        try:
            # Enter alternate screen
            enter_alt_screen()
            hide_cursor()
            self._in_alt_screen = True
            self._cursor_hidden = True
            
            yield
            
        finally:
            # Always restore terminal state
            self.cleanup()
    
    def cleanup(self):
        """Clean up terminal state"""
        if self._cursor_hidden:
            show_cursor()
            self._cursor_hidden = False
        
        if self._in_alt_screen:
            exit_alt_screen()
            self._in_alt_screen = False
        
        if self.live_display:
            self.live_display.stop()
    
    def read_key(self, timeout: float = 0.1) -> Optional[str]:
        """Read a single key press with timeout"""
        if not sys.stdin.isatty():
            return None
        
        # Check if input is available
        ready, _, _ = select.select([sys.stdin], [], [], timeout)
        if not ready:
            return None
        
        # Read available data
        data = sys.stdin.read(1)
        if not data:
            return None
        
        # Handle multi-byte sequences
        while True:
            # Try to parse what we have
            keys = self.key_parser.feed(data)
            if keys:
                return keys[0]
            
            # Check for more data (for escape sequences)
            ready, _, _ = select.select([sys.stdin], [], [], 0.01)
            if not ready:
                break
            
            more_data = sys.stdin.read(1)
            if not more_data:
                break
            data += more_data
        
        # If parsing failed, return the original data as-is
        return data if len(data) == 1 else None
    
    def create_live_display(self, auto_refresh: bool = True, refresh_rate: float = 10) -> LiveDisplay:
        """Create a live display instance"""
        self.live_display = LiveDisplay(
            auto_refresh=auto_refresh,
            refresh_per_second=refresh_rate
        )
        return self.live_display
    
    def render_frame(self, lines: List[str]):
        """Render a frame to the terminal"""
        if self.live_display:
            self.live_display.set_content(lines)
        else:
            # Direct rendering
            self._update_size()
            output = TerminalControl.move_to(0, 0)
            
            for y in range(self.height):
                if y < len(lines):
                    line = lines[y]
                    if len(line) > self.width:
                        line = line[:self.width]
                    else:
                        line = line.ljust(self.width)
                else:
                    line = " " * self.width
                
                output += line
                if y < self.height - 1:
                    output += "\r\n"
            
            TerminalControl.write(output)
    
    def clear_screen(self):
        """Clear the terminal screen"""
        TerminalControl.write(TerminalControl.clear_and_home())
    
    def move_cursor(self, x: int, y: int):
        """Move cursor to position"""
        TerminalControl.write(TerminalControl.move_to(x, y))
    
    def style_text(self, text: str, fg_color=None, bg_color=None, 
                   bold: bool = False, italic: bool = False, underline: bool = False) -> str:
        """Style text with colors and formatting"""
        return self.color_profile.style_text(text, fg_color, bg_color, bold, italic, underline)
    
    def detect_size_changes(self):
        """Check for terminal size changes"""
        self._update_size()
    
    def setup_signal_handlers(self):
        """Setup signal handlers for clean exit"""
        def signal_handler(signum, frame):
            self.cleanup()
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        # Handle window resize
        def resize_handler(signum, frame):
            self.detect_size_changes()
        
        signal.signal(signal.SIGWINCH, resize_handler)


class TerminalApp:
    """Base class for terminal applications using the unified manager"""
    
    def __init__(self):
        self.terminal = TerminalManager()
        self.running = False
        
        # Setup terminal callbacks
        self.terminal.on_key_press = self.handle_key
        self.terminal.on_resize = self.handle_resize
        
        # Setup signal handlers
        self.terminal.setup_signal_handlers()
    
    def handle_key(self, key: str) -> bool:
        """Handle key press. Return True to consume the key."""
        if key == '\x03':  # Ctrl+C
            self.quit()
            return True
        return False
    
    def handle_resize(self, width: int, height: int):
        """Handle terminal resize"""
        pass
    
    def render(self) -> List[str]:
        """Render the application. Override in subclasses."""
        return [f"Terminal App ({self.terminal.width}x{self.terminal.height})"]
    
    def run(self):
        """Run the terminal application"""
        try:
            with self.terminal.alternate_screen():
                with self.terminal.raw_mode():
                    # Create live display
                    live_display = self.terminal.create_live_display()
                    
                    with live_display:
                        self.running = True
                        
                        # Main loop
                        while self.running:
                            # Update display
                            content = self.render()
                            live_display.set_content(content)
                            
                            # Handle input
                            key = self.terminal.read_key(timeout=0.1)
                            if key:
                                if self.handle_key(key):
                                    continue
                            
                            # Check for size changes
                            self.terminal.detect_size_changes()
        
        except KeyboardInterrupt:
            pass
        finally:
            self.terminal.cleanup()
    
    def quit(self):
        """Quit the application"""
        self.running = False


# Convenience functions
def create_terminal_manager() -> TerminalManager:
    """Create a new terminal manager instance"""
    return TerminalManager()


def run_with_alt_screen(func: Callable[[], None]):
    """Run a function with alternate screen enabled"""
    terminal = TerminalManager()
    try:
        with terminal.alternate_screen():
            with terminal.raw_mode():
                func()
    finally:
        terminal.cleanup()