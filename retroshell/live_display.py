"""
Live display system with non-blocking rendering copied from Rich's Live
Provides smooth terminal updates without scroll issues.
"""
import sys
import threading
import time
from contextlib import contextmanager
from typing import List, Optional, Callable, Any
from threading import Event, RLock, Thread

from .terminal_control import TerminalControl


class RefreshThread(Thread):
    """Background thread for automatic refresh, copied from Rich's _RefreshThread"""
    
    def __init__(self, live_display: 'LiveDisplay', refresh_per_second: float):
        super().__init__(daemon=True)
        self.live_display = live_display
        self.refresh_per_second = refresh_per_second
        self.done = Event()
    
    def stop(self):
        """Stop the refresh thread"""
        self.done.set()
    
    def run(self):
        """Run the refresh loop"""
        while not self.done.wait(1 / self.refresh_per_second):
            with self.live_display._lock:
                if not self.done.is_set():
                    self.live_display.refresh()


class LiveDisplay:
    """Live display with automatic refresh, inspired by Rich's Live class"""
    
    def __init__(self, 
                 auto_refresh: bool = True,
                 refresh_per_second: float = 4,
                 redirect_stdout: bool = True,
                 redirect_stderr: bool = True):
        """
        Initialize live display
        
        Args:
            auto_refresh: Enable automatic refresh
            refresh_per_second: Refresh rate
            redirect_stdout: Capture stdout during display
            redirect_stderr: Capture stderr during display
        """
        assert refresh_per_second > 0, "refresh_per_second must be > 0"
        
        self._auto_refresh = auto_refresh
        self._refresh_per_second = refresh_per_second
        self._redirect_stdout = redirect_stdout
        self._redirect_stderr = redirect_stderr
        
        self._lock = RLock()
        self._refresh_thread: Optional[RefreshThread] = None
        self._started = False
        self._content: List[str] = []
        self._last_content_hash: Optional[int] = None
        
        # For stdout/stderr redirection
        self._restore_stdout: Optional[Any] = None
        self._restore_stderr: Optional[Any] = None
        
        # Terminal dimensions
        self._width = 80
        self._height = 24
        self._update_dimensions()
    
    def _update_dimensions(self):
        """Update terminal dimensions"""
        try:
            import os
            size = os.get_terminal_size()
            self._width = size.columns
            self._height = size.lines
        except OSError:
            pass  # Keep defaults
    
    def set_content(self, lines: List[str]):
        """Set the content to display"""
        with self._lock:
            self._content = lines.copy()
            if self._started and not self._auto_refresh:
                self.refresh()
    
    def update_content(self, content_generator: Callable[[], List[str]]):
        """Update content using a generator function"""
        with self._lock:
            self._content = content_generator()
            if self._started and not self._auto_refresh:
                self.refresh()
    
    def refresh(self):
        """Refresh the display - render current content"""
        if not self._started:
            return
        
        with self._lock:
            self._update_dimensions()
            
            # Check if content changed to avoid unnecessary renders
            content_hash = hash(tuple(self._content))
            if content_hash == self._last_content_hash:
                return
            self._last_content_hash = content_hash
            
            self._render_content()
    
    def _render_content(self):
        """Render content to terminal"""
        # Move to top-left and prepare for rendering
        output = TerminalControl.move_to(0, 0)
        
        # Render each line, padding or truncating as needed
        for y in range(self._height):
            if y < len(self._content):
                line = self._content[y]
                # Truncate line if too long, pad if too short
                if len(line) > self._width:
                    line = line[:self._width]
                else:
                    line = line.ljust(self._width)
            else:
                # Empty line
                line = " " * self._width
            
            output += line
            
            # Don't move to next line on last row (prevents scrolling)
            if y < self._height - 1:
                output += "\r\n"
        
        # Write everything at once to minimize flicker
        sys.stdout.write(output)
        sys.stdout.flush()
    
    @contextmanager
    def display(self):
        """Context manager for live display"""
        try:
            self.start()
            yield self
        finally:
            self.stop()
    
    def start(self):
        """Start the live display"""
        if self._started:
            return
        
        with self._lock:
            self._started = True
            
            # Redirect stdout/stderr if requested
            if self._redirect_stdout:
                self._restore_stdout = sys.stdout
                sys.stdout = _NullFile()
            
            if self._redirect_stderr:
                self._restore_stderr = sys.stderr
                sys.stderr = _NullFile()
            
            # Start auto-refresh thread if enabled
            if self._auto_refresh:
                self._refresh_thread = RefreshThread(self, self._refresh_per_second)
                self._refresh_thread.start()
            
            # Initial refresh
            self.refresh()
    
    def stop(self):
        """Stop the live display"""
        if not self._started:
            return
        
        with self._lock:
            self._started = False
            
            # Stop refresh thread
            if self._refresh_thread:
                self._refresh_thread.stop()
                self._refresh_thread.join(timeout=0.5)
                self._refresh_thread = None
            
            # Restore stdout/stderr
            if self._restore_stdout:
                sys.stdout = self._restore_stdout
                self._restore_stdout = None
            
            if self._restore_stderr:
                sys.stderr = self._restore_stderr
                self._restore_stderr = None
    
    def __enter__(self):
        """Context manager entry"""
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.stop()


class _NullFile:
    """Null file object to redirect output during live display"""
    
    def write(self, text: str) -> int:
        return len(text)
    
    def writelines(self, lines) -> None:
        pass
    
    def flush(self) -> None:
        pass
    
    def close(self) -> None:
        pass


class Screen:
    """Screen buffer for managing display content"""
    
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.buffer: List[List[str]] = [[' ' for _ in range(width)] for _ in range(height)]
        self._cursor_x = 0
        self._cursor_y = 0
    
    def clear(self):
        """Clear the screen buffer"""
        for row in self.buffer:
            for i in range(len(row)):
                row[i] = ' '
        self._cursor_x = 0
        self._cursor_y = 0
    
    def write_at(self, x: int, y: int, text: str):
        """Write text at specific position"""
        if 0 <= y < self.height:
            for i, char in enumerate(text):
                if 0 <= x + i < self.width:
                    self.buffer[y][x + i] = char
    
    def get_lines(self) -> List[str]:
        """Get screen content as list of lines"""
        return [''.join(row) for row in self.buffer]
    
    def resize(self, width: int, height: int):
        """Resize the screen buffer"""
        if width == self.width and height == self.height:
            return
        
        # Create new buffer
        new_buffer = [[' ' for _ in range(width)] for _ in range(height)]
        
        # Copy existing content
        for y in range(min(height, self.height)):
            for x in range(min(width, self.width)):
                new_buffer[y][x] = self.buffer[y][x]
        
        self.width = width
        self.height = height
        self.buffer = new_buffer


# Convenience functions
def create_live_display(auto_refresh: bool = True, refresh_rate: float = 4) -> LiveDisplay:
    """Create a new LiveDisplay instance"""
    return LiveDisplay(auto_refresh=auto_refresh, refresh_per_second=refresh_rate)


def render_lines_to_screen(lines: List[str], width: int, height: int) -> List[str]:
    """Render lines to fit screen dimensions"""
    screen = Screen(width, height)
    
    for y, line in enumerate(lines[:height]):
        screen.write_at(0, y, line)
    
    return screen.get_lines()