"""
Debug logging utilities for RetroShell
Provides safe debug logging that doesn't interfere with terminal rendering
"""
import os
import sys
import time
from typing import Any
from datetime import datetime


class DebugLogger:
    """Safe debug logger that writes to file instead of stdout"""
    
    def __init__(self, log_file: str = "retroshell_debug.log", enabled: bool = None):
        # Use absolute path in project directory
        if not os.path.isabs(log_file):
            # Get the directory of this file and go up to project root
            project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            self.log_file = os.path.join(project_root, log_file)
        else:
            self.log_file = log_file
            
        # Check environment variable or default to True for debugging
        if enabled is None:
            self.enabled = os.getenv('RETROSHELL_DEBUG', '1').lower() in ('1', 'true', 'yes')
        else:
            self.enabled = enabled
        
        # Initialize log file
        if self.enabled:
            try:
                with open(self.log_file, 'w') as f:
                    f.write(f"=== RetroShell Debug Log Started at {datetime.now()} ===\n")
                    f.write(f"Log file: {self.log_file}\n")
            except (OSError, IOError) as e:
                # Try to write to /tmp as fallback
                try:
                    self.log_file = f"/tmp/retroshell_debug_{os.getpid()}.log"
                    with open(self.log_file, 'w') as f:
                        f.write(f"=== RetroShell Debug Log Started at {datetime.now()} ===\n")
                        f.write(f"Fallback log file: {self.log_file}\n")
                        f.write(f"Original error: {e}\n")
                except:
                    self.enabled = False  # Disable if can't write anywhere
    
    def log(self, message: str, category: str = "DEBUG"):
        """Log a debug message to file"""
        if not self.enabled:
            return
        
        try:
            timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]  # milliseconds
            with open(self.log_file, 'a') as f:
                f.write(f"[{timestamp}] {category}: {message}\n")
                f.flush()  # Ensure immediate write
        except (OSError, IOError):
            pass  # Silently fail to avoid breaking app
    
    def key_event(self, key: str, handler: str = "", result: Any = None):
        """Log key events"""
        msg = f"Key: {repr(key)}"
        if handler:
            msg += f" -> {handler}"
        if result is not None:
            msg += f" = {result}"
        self.log(msg, "KEY")
    
    def layout_event(self, event: str, widget: str = "", details: str = ""):
        """Log layout events"""
        msg = f"Layout {event}"
        if widget:
            msg += f" [{widget}]"
        if details:
            msg += f": {details}"
        self.log(msg, "LAYOUT")
    
    def widget_event(self, widget_type: str, event: str, details: str = ""):
        """Log widget events"""
        msg = f"{widget_type}.{event}"
        if details:
            msg += f": {details}"
        self.log(msg, "WIDGET")
    
    def render_event(self, stage: str, details: str = ""):
        """Log rendering events"""
        msg = f"Render {stage}"
        if details:
            msg += f": {details}"
        self.log(msg, "RENDER")


# Global debug logger instance
_debug_logger = None

def get_debug_logger() -> DebugLogger:
    """Get the global debug logger instance"""
    global _debug_logger
    if _debug_logger is None:
        _debug_logger = DebugLogger()
    return _debug_logger

def debug_log(message: str, category: str = "DEBUG"):
    """Convenience function for debug logging"""
    get_debug_logger().log(message, category)

def debug_key(key: str, handler: str = "", result: Any = None):
    """Convenience function for key event logging"""
    get_debug_logger().key_event(key, handler, result)

def debug_layout(event: str, widget: str = "", details: str = ""):
    """Convenience function for layout event logging"""
    get_debug_logger().layout_event(event, widget, details)

def debug_widget(widget_type: str, event: str, details: str = ""):
    """Convenience function for widget event logging"""
    get_debug_logger().widget_event(widget_type, event, details)

def debug_render(stage: str, details: str = ""):
    """Convenience function for render event logging"""
    get_debug_logger().render_event(stage, details)


# Context manager for debug sections
class DebugSection:
    """Context manager for grouping related debug messages"""
    
    def __init__(self, section_name: str):
        self.section_name = section_name
        self.logger = get_debug_logger()
    
    def __enter__(self):
        self.logger.log(f">>> ENTER {self.section_name}", "SECTION")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.logger.log(f"<<< EXIT {self.section_name}", "SECTION")
        if exc_type:
            self.logger.log(f"EXCEPTION in {self.section_name}: {exc_val}", "ERROR")