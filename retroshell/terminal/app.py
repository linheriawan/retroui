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
from ..config.loader import seq, key as get_key, keys, apply_sec, flush_sec
from ..utils.debug import debug_key, debug_log
from .key_parser import KeyParser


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
        
        # Key parser for proper ANSI sequence handling
        self.key_parser = KeyParser()
        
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
            # Enter alternate screen using config
            apply_sec('screen.enter_alt_screen')
            sys.stdout.write(seq('line.disable_wrapping'))
            sys.stdout.write(seq('screen.enable_alt_buffer'))
            sys.stdout.write(seq('mouse.enable_reporting'))
            sys.stdout.write(seq('mouse.enable_motion'))
            sys.stdout.write(seq('mouse.enable_wheel'))
            sys.stdout.write(seq('mouse.enable_sgr'))
            sys.stdout.write(seq('screen.clear_screen'))
            flush_sec()
            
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
            sys.stdout.write(seq('cursor.hide'))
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
            # Restore terminal state using config - order matters!
            sys.stdout.write(seq('cursor.show'))
            sys.stdout.write(seq('mouse.disable_sgr'))
            sys.stdout.write(seq('mouse.disable_wheel'))
            sys.stdout.write(seq('mouse.disable_motion'))
            sys.stdout.write(seq('mouse.disable_reporting'))
            sys.stdout.write(seq('screen.disable_alt_buffer'))
            sys.stdout.write(seq('paste.disable_bracketed'))
            sys.stdout.write(seq('focus.disable_events'))
            sys.stdout.write(seq('line.enable_wrapping'))
            sys.stdout.write(seq('screen.exit_alt_screen'))
            sys.stdout.write(seq('style.reset_all'))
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
                sys.stdout.write("\x1b[?25h\x1b[?1000l\x1b[?47l\x1b[?7h\x1b[?1049l\x1b[0m")
                sys.stdout.flush()
            except:
                pass
    
    def _emergency_cleanup(self):
        """Emergency cleanup function for atexit"""
        if self._in_alt_screen:
            try:
                sys.stdout.write("\x1b[?25h\x1b[?1000l\x1b[?47l\x1b[?7h\x1b[?1049l\x1b[0m")
                sys.stdout.flush()
            except:
                pass
    
    def _read_key(self, timeout: float = 0.1) -> Optional[str]:
        """Read and parse a key with timeout using proper ANSI sequence parsing"""
        try:
            if not sys.stdin.isatty():
                import time
                time.sleep(timeout)
                return None
            
            ready, _, _ = select.select([sys.stdin], [], [], timeout)
            if not ready:
                return None
                
            # Read available data (up to reasonable buffer size)
            data = sys.stdin.buffer.read1(1024)
            if not data:
                return None
                
            # Decode the raw bytes
            try:
                text_data = data.decode('utf-8', errors='replace')
            except UnicodeDecodeError:
                # Fallback for non-UTF8 data
                text_data = data.decode('latin-1', errors='replace')
            
            debug_log(f"Raw input data: {repr(text_data)}")
            
            # Feed to parser and get parsed keys
            parsed_keys = self.key_parser.feed(text_data)
            
            # Return first parsed key if any
            if parsed_keys:
                key = parsed_keys[0]
                debug_log(f"Parsed key: {repr(key)}")
                return key
            
            return None
            
        except (OSError, KeyboardInterrupt):
            return 'ctrl+c'  # Use the parsed key format
        except Exception as e:
            debug_log(f"Key reading error: {e}")
            return None
    
    def _default_key_handler(self, key: str) -> bool:
        """Default key handler with smart layout/widget routing"""
        debug_key(key, "TerminalApp._default_key_handler")
        
        # Handle global terminal commands first
        if key == 'ctrl+c':  # KeyParser returns 'ctrl+c' for Ctrl+C
            debug_log("Ctrl+C detected, stopping app")
            self.stop()
            return True
        elif key == 'escape':  # KeyParser returns 'escape' for Escape key
            debug_log("Escape key detected, stopping app")
            self.stop()
            return True
        
        # Handle mouse events
        if key.startswith('mouse_'):
            return self._handle_mouse_event(key)
        
        # Try to route to layout if available
        if self.layout and hasattr(self.layout, 'handle_key'):
            debug_log("Routing key to layout")
            result = self.layout.handle_key(key)
            debug_key(key, "layout.handle_key", result)
            if result:
                return True
        
        return False
    
    def _handle_mouse_event(self, mouse_event: str) -> bool:
        """Handle mouse events by routing them to appropriate widgets"""
        try:
            # Parse mouse event: mouse_{event_type}_{button}_{x}_{y}
            parts = mouse_event.split('_')
            if len(parts) < 4:
                return False
            
            event_type = parts[1]  # press/release
            button = int(parts[2])
            x = int(parts[3])
            y = int(parts[4]) if len(parts) > 4 else 0
            
            debug_log(f"Mouse event: {event_type} button={button} at ({x},{y})")
            
            if self.layout and hasattr(self.layout, 'handle_mouse'):
                return self.layout.handle_mouse(x, y, mouse_event)
                
        except (ValueError, IndexError) as e:
            debug_log(f"Error parsing mouse event: {e}")
            return False
        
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
                            debug_key(key, "received")
                            # Process key through handler
                            handler = self.key_handler or self._default_key_handler
                            try:
                                result = handler(key)
                                debug_key(key, "handler_result", result)
                                if result:
                                    self.needs_render = True
                            except Exception as e:
                                debug_log(f"Exception in key handler: {e}")
                                # Continue on handler errors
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