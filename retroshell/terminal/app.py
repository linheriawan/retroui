"""
Terminal application manager
Handles terminal lifecycle, input, and fullscreen rendering like Rich's Live
"""
import sys
import select
import termios
import tty
import signal
import atexit
from contextlib import contextmanager
from typing import Callable, Optional, Any


class TerminalApp:
    """Terminal application manager inspired by Rich's Live"""
    
    def __init__(self, layout_renderer, key_handler: Optional[Callable] = None, refresh_rate: float = 10):
        self.layout_renderer = layout_renderer
        self.key_handler = key_handler
        self.refresh_rate = refresh_rate
        self.running = False
        self.needs_render = True
        
        # Terminal state
        self._original_attrs = None
        self._in_alt_screen = False
        
        # Layout for smart key handling
        self.layout = getattr(layout_renderer, 'layout', None)
        
        # Setup signal handlers for graceful resize and cleanup
        signal.signal(signal.SIGWINCH, self._handle_resize)
        signal.signal(signal.SIGINT, self._handle_interrupt)
        signal.signal(signal.SIGTERM, self._handle_interrupt)
        
        # Register cleanup function to run on exit
        atexit.register(self._emergency_cleanup)
    
    def _handle_resize(self, signum, frame):
        """Handle terminal resize signal"""
        self.needs_render = True
    
    def _handle_interrupt(self, signum, frame):
        """Handle interrupt signals for clean exit"""
        self.stop()
        # Force cleanup if we're in alt screen
        if self._in_alt_screen:
            self._cleanup_terminal()
    
    @contextmanager
    def _raw_mode(self):
        """Raw terminal mode context manager"""
        old_settings = None
        try:
            if sys.stdin.isatty():
                old_settings = termios.tcgetattr(sys.stdin.fileno())
                tty.setraw(sys.stdin.fileno())
            yield
        except (termios.error, OSError):
            yield
        finally:
            if old_settings:
                try:
                    termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, old_settings)
                except (termios.error, OSError):
                    pass
    
    @contextmanager
    def _alt_screen(self):
        """Alternate screen context manager with proper cleanup"""
        attrs_before = None
        is_interactive = sys.stdin.isatty() and sys.stdout.isatty()
        
        # Store original terminal attributes
        if is_interactive:
            try:
                attrs_before = termios.tcgetattr(sys.stdin.fileno())
            except (termios.error, OSError):
                attrs_before = None
        
        try:
            # Enter alternate screen
            sys.stdout.write("\x1b[?1049h")  # Alt screen
            sys.stdout.write("\x1b[?7l")     # Disable line wrapping
            sys.stdout.write("\x1b[H\x1b[2J") # Clear and home
            sys.stdout.flush()
            
            # Configure terminal attributes for interactive mode
            if attrs_before and is_interactive:
                try:
                    newattr = list(attrs_before)
                    # Disable ECHO, ICANON, IEXTEN, ISIG
                    newattr[tty.LFLAG] = newattr[tty.LFLAG] & ~(
                        termios.ECHO | termios.ICANON | termios.IEXTEN | termios.ISIG
                    )
                    # Disable flow control and CR/NL translation
                    newattr[tty.IFLAG] = newattr[tty.IFLAG] & ~(
                        termios.IXON | termios.IXOFF | termios.ICRNL | 
                        termios.INLCR | termios.IGNCR
                    )
                    # Set VMIN for immediate character reading
                    newattr[tty.CC][termios.VMIN] = 1
                    termios.tcsetattr(sys.stdin.fileno(), termios.TCSANOW, newattr)
                except (termios.error, OSError):
                    pass
            
            # Additional terminal control
            sys.stdout.write("\x1b[?25l")     # Hide cursor
            sys.stdout.write("\x1b[?1004h")   # Enable FocusIn/FocusOut
            sys.stdout.write("\x1b[?2004h")   # Enable bracketed paste
            sys.stdout.flush()
            
            self._in_alt_screen = True
            yield
            
        except Exception as e:
            # Ensure cleanup on any exception
            self._cleanup_terminal(attrs_before)
            raise
        finally:
            # Always cleanup
            self._cleanup_terminal(attrs_before)
    
    def _cleanup_terminal(self, attrs_before=None):
        """Ensure terminal is properly restored"""
        try:
            # Restore terminal state - order matters!
            sys.stdout.write("\x1b[?25h")     # Show cursor
            sys.stdout.write("\x1b[?2004l")   # Disable bracketed paste
            sys.stdout.write("\x1b[?1004l")   # Disable FocusIn/FocusOut
            sys.stdout.write("\x1b[?7h")      # Enable line wrapping
            sys.stdout.write("\x1b[?1049l")   # Exit alt screen
            sys.stdout.write("\x1b[0m")       # Reset all attributes
            sys.stdout.write("\x1b[H\x1b[2J") # Clear screen
            sys.stdout.flush()
            
            self._in_alt_screen = False
            
            # Restore original terminal attributes
            if attrs_before and sys.stdin.isatty():
                try:
                    termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, attrs_before)
                except (termios.error, OSError):
                    pass
        except Exception:
            # Last resort cleanup
            try:
                sys.stdout.write("\x1b[?1049l\x1b[0m\x1b[H\x1b[2J")
                sys.stdout.flush()
            except:
                pass
    
    def _emergency_cleanup(self):
        """Emergency cleanup function for atexit"""
        if self._in_alt_screen:
            try:
                sys.stdout.write("\x1b[?1049l\x1b[0m\x1b[H\x1b[2J")
                sys.stdout.flush()
            except:
                pass
    
    def _read_key(self, timeout: float = 0.1) -> Optional[str]:
        """Read a key with timeout"""
        try:
            if not sys.stdin.isatty():
                # In non-interactive mode, simulate timeout
                import time
                time.sleep(timeout)
                return None
            
            ready, _, _ = select.select([sys.stdin], [], [], timeout)
            if ready:
                return sys.stdin.read(1)
            return None
        except (OSError, KeyboardInterrupt):
            return '\x03'  # Return Ctrl+C on error
    
    def _default_key_handler(self, key: str) -> bool:
        """Default key handler with smart layout/widget routing"""
        # Handle global terminal commands first
        if key == '\x03' or key == '\x1b':  # Ctrl+C or Escape
            self.stop()
            return True
        
        # Try to route to layout if available
        if self.layout and hasattr(self.layout, 'handle_key'):
            if self.layout.handle_key(key):
                return True
        
        return False
    
    def start(self):
        """Start the terminal application"""
        self.running = True
        self.needs_render = True
        
        try:
            with self._alt_screen():
                with self._raw_mode():
                    while self.running:
                        # Handle input
                        key = self._read_key(timeout=1.0/self.refresh_rate)
                        if key:
                            # Process key through handler
                            handler = self.key_handler or self._default_key_handler
                            try:
                                if handler(key):
                                    self.needs_render = True
                            except Exception as e:
                                # Log error but continue
                                pass
                        
                        # Render if needed
                        if self.needs_render:
                            try:
                                # Clear screen and render layout
                                sys.stdout.write('\x1b[H\x1b[2J')  # Clear screen and home cursor
                                
                                # Always use the layout renderer's fullscreen method
                                content = self.layout_renderer.render_fullscreen()
                                
                                sys.stdout.write(content)
                                sys.stdout.flush()
                                self.needs_render = False
                            except Exception as e:
                                # Continue on render errors
                                pass
                                
        except KeyboardInterrupt:
            self.running = False
    
    
    def stop(self):
        """Stop the terminal application"""
        self.running = False
    
    def refresh(self):
        """Force a refresh on next iteration"""
        self.needs_render = True