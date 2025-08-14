"""
Panel widget for RetroShell
"""
from typing import List, Optional
from .widget import Widget
from ..utils.display import get_text_width, get_char_width
from ..config.loader import key as get_key
from ..utils.debug import debug_widget


class Panel(Widget):
    """Container widget with border"""
    
    def __init__(self, x=0, y=0, width=20, height=10, title="", border=True, content=None, 
                 scrollable=False, **kwargs):
        # Panels are non-focusable by default unless they're scrollable
        if 'focusable' not in kwargs:
            kwargs['focusable'] = scrollable
        super().__init__(x, y, width, height, **kwargs)
        self.scrollable = scrollable
        self.title = title
        self.border = border
        
        # Process content to handle multi-line strings
        processed_content = []
        for item in (content or []):
            if isinstance(item, str) and '\n' in item:
                # Split multi-line strings into separate lines
                processed_content.extend(item.strip().split('\n'))
            else:
                processed_content.append(str(item))
        
        self.content = processed_content  # List of strings for panel content
        self.content_x = x + (1 if border else 0)
        self.content_y = y + (1 if border else 0)
        self.content_width = width - (2 if border else 0)
        self.content_height = height - (2 if border else 0)
        
        # Scroll state for content
        self.scroll_offset = 0
        self.max_scroll = 0
        
        # Text selection properties (for scrollable containers)
        self.selection_start_line = None
        self.selection_end_line = None
        self.selection_active = False
        
        # Mark as having explicit size if dimensions were provided
        if width != 20 or height != 10:
            self._explicit_size = True
    
    def render(self) -> List[str]:
        """Render panel with clean Textual-style appearance"""
        if not self.visible:
            return []
        
        # Update scroll bounds
        content_lines = len(self.content) if self.content else 0
        # Calculate visible content height: total height minus title line (if any)
        # Note: current Panel design doesn't render actual borders, just styled backgrounds
        title_height = 1 if self.title else 0
        visible_content_height = self.height - title_height
        self.max_scroll = max(0, content_lines - visible_content_height)
        self.scroll_offset = max(0, min(self.scroll_offset, self.max_scroll))
        
        # Textual-style clean colors - use layout background as default
        bg_color = self.style.get('bg_color', '235')   # Layout background (very dark gray)
        fg_color = self.style.get('fg_color', '97')    # Bright white text
        title_bg = '104'  # Light blue for title
        
        # Indicate focus with subtle border or color change
        if self.focused and hasattr(self, 'content') and self.content:
            # Slightly brighter background when focused and scrollable
            if self.max_scroll > 0:
                bg_color = '236'  # Slightly lighter gray when focused and scrollable
        
        lines = []
        
        for i in range(self.height):
            if i == 0 and self.title:
                # Title line - centered with different background
                title_display_width = get_text_width(self.title)
                title_padding = (self.width - title_display_width) // 2
                left_pad = " " * title_padding
                right_pad = " " * (self.width - title_display_width - title_padding)
                title_line = left_pad + self.title + right_pad
                line = f"\x1b[{title_bg};30m{title_line}\x1b[0m"  # Dark text on light blue
            else:
                # Content line with scroll offset
                content_line_index = (i - (1 if self.title else 0)) + self.scroll_offset
                
                if (hasattr(self, 'content') and self.content and 
                    content_line_index < len(self.content)):
                    # Line with content - pad to full width accounting for display width
                    content_text = str(self.content[content_line_index])
                    content_display_width = get_text_width(content_text)
                    
                    if content_display_width > self.width:
                        # Truncate text that's too wide (need to be careful with emoji)
                        truncated = ""
                        current_width = 0
                        for char in content_text:
                            char_width = get_char_width(char)
                            if current_width + char_width > self.width:
                                break
                            truncated += char
                            current_width += char_width
                        content_text = truncated
                        content_display_width = current_width
                    
                    # Check if this line is selected
                    line_bg = bg_color
                    line_fg = fg_color
                    if (self.selection_active and 
                        self.selection_start_line is not None and 
                        self.selection_end_line is not None):
                        start_line = min(self.selection_start_line, self.selection_end_line)
                        end_line = max(self.selection_start_line, self.selection_end_line)
                        if start_line <= content_line_index <= end_line:
                            line_bg = '44'   # Blue selection background
                            line_fg = '255'  # Bright white text
                    
                    # Pad with spaces to fill remaining width
                    padding_needed = self.width - content_display_width
                    content_text = content_text + (" " * padding_needed)
                    
                    line = f"\x1b[{line_bg};{line_fg}m{content_text}\x1b[0m"
                else:
                    # Empty line with background
                    line = f"\x1b[{bg_color}m{' ' * self.width}\x1b[0m"
            
            lines.append(line)
        
        return lines
    
    def handle_key(self, key: str) -> bool:
        """Handle keyboard input for scrolling and text selection"""
        debug_widget("Panel", "handle_key", f"key={repr(key)}, scrollable={self.scrollable}, focusable={self.focusable}, max_scroll={self.max_scroll}")
        
        # Only handle keys if this panel is focusable/scrollable
        if not self.focusable or not self.scrollable:
            debug_widget("Panel", "not_handling", f"focusable={self.focusable}, scrollable={self.scrollable}")
            return False
        
        # Handle text selection keys
        if key == 'shift+up' or key == 'shift+down':
            return self._handle_text_selection(key)
        elif key == 'ctrl+a':  # Select all
            return self._select_all_text()
        elif key == 'ctrl+y':  # Copy selection (Ctrl+Y instead of Ctrl+C)
            return self._copy_selection()
        elif key == 'escape':  # Clear selection
            return self._clear_selection()
        
        # Handle scrolling (only if there's content to scroll)
        if self.max_scroll <= 0:
            debug_widget("Panel", "no_scroll_available", f"max_scroll={self.max_scroll}")
            return False
        
        # Handle scroll keys (vertical and horizontal)
        handled = False
        old_offset = self.scroll_offset
        
        if key in ['up', 'scroll_up']:  # KeyParser returns 'up' for up arrow, 'scroll_up' for tmux scroll
            self.scroll_offset = max(0, self.scroll_offset - 1)
            handled = True
        elif key in ['down', 'scroll_down']:  # KeyParser returns 'down' for down arrow, 'scroll_down' for tmux scroll
            self.scroll_offset = min(self.max_scroll, self.scroll_offset + 1)
            handled = True
        elif key in ['left', 'scroll_left']:  # Horizontal scroll left
            # For now, horizontal scroll just moves content view left
            # Could be enhanced to support horizontal content scrolling
            debug_widget("Panel", "horizontal_scroll_left", "Horizontal scrolling not fully implemented yet")
            handled = True
        elif key in ['right', 'scroll_right']:  # Horizontal scroll right
            debug_widget("Panel", "horizontal_scroll_right", "Horizontal scrolling not fully implemented yet")
            handled = True
        elif key == 'pageup':
            visible_lines = self.height - (2 if self.title else 0) - 2  # Account for borders
            self.scroll_offset = max(0, self.scroll_offset - visible_lines)
            handled = True
        elif key == 'pagedown':
            visible_lines = self.height - (2 if self.title else 0) - 2
            self.scroll_offset = min(self.max_scroll, self.scroll_offset + visible_lines)
            handled = True
        elif key == 'home':
            self.scroll_offset = 0
            handled = True
        elif key == 'end':
            self.scroll_offset = self.max_scroll
            handled = True
        
        if handled and old_offset != self.scroll_offset:
            debug_widget("Panel", "scrolled", f"from={old_offset} to={self.scroll_offset}")
            return True
        
        return False
    
    def _handle_text_selection(self, key: str) -> bool:
        """Handle text selection with Shift+Up/Down"""
        if not self.content:
            return False
            
        current_line = self.scroll_offset
        
        if not self.selection_active:
            # Start selection
            self.selection_start_line = current_line
            self.selection_end_line = current_line
            self.selection_active = True
        
        # Extend selection
        if key == 'shift+up' and current_line > 0:
            self.selection_end_line = current_line - 1
            self.scroll_offset = max(0, self.scroll_offset - 1)
        elif key == 'shift+down' and current_line < len(self.content) - 1:
            self.selection_end_line = current_line + 1  
            self.scroll_offset = min(self.max_scroll, self.scroll_offset + 1)
        
        debug_widget("Panel", "text_selection", f"lines {self.selection_start_line}-{self.selection_end_line}")
        return True
    
    def _select_all_text(self) -> bool:
        """Select all text in the panel"""
        if not self.content:
            return False
            
        self.selection_start_line = 0
        self.selection_end_line = len(self.content) - 1
        self.selection_active = True
        debug_widget("Panel", "select_all", f"lines 0-{len(self.content)-1}")
        return True
    
    def _copy_selection(self) -> bool:
        """Copy selected text to system clipboard (if available)"""
        if not self.selection_active or not self.content:
            return False
            
        start = min(self.selection_start_line, self.selection_end_line)
        end = max(self.selection_start_line, self.selection_end_line)
        
        selected_text = '\n'.join(self.content[start:end+1])
        
        # Try to copy to clipboard using system commands
        try:
            import subprocess
            import sys
            if sys.platform == "darwin":  # macOS
                subprocess.run(['pbcopy'], input=selected_text, text=True, check=True)
            elif sys.platform.startswith("linux"):  # Linux
                subprocess.run(['xclip', '-selection', 'clipboard'], input=selected_text, text=True, check=True)
            debug_widget("Panel", "copied_to_clipboard", f"lines {start}-{end}")
        except Exception:
            debug_widget("Panel", "clipboard_failed", "could not copy to clipboard")
            
        return True
    
    def _clear_selection(self) -> bool:
        """Clear current text selection"""
        self.selection_active = False
        self.selection_start_line = None
        self.selection_end_line = None
        debug_widget("Panel", "selection_cleared", "")
        return True
    
    def handle_mouse(self, x: int, y: int, event: str) -> bool:
        """Handle mouse events for text selection"""
        if not self.focusable or not self.scrollable:
            return False
        
        debug_widget("Panel", "handle_mouse", f"event={event}, x={x}, y={y}")
        
        # Convert screen coordinates to content coordinates
        content_x = x - self.x
        content_y = y - self.y
        
        # Check if click is within panel bounds
        if not (0 <= content_x < self.width and 0 <= content_y < self.height):
            return False
        
        # Calculate which line was clicked (accounting for title and scroll offset)
        title_offset = 1 if self.title else 0
        clicked_line = (content_y - title_offset) + self.scroll_offset
        
        if clicked_line < 0 or not self.content or clicked_line >= len(self.content):
            return False
        
        if event.startswith('mouse_press'):
            # Start text selection
            self.selection_start_line = clicked_line
            self.selection_end_line = clicked_line
            self.selection_active = True
            debug_widget("Panel", "mouse_selection_start", f"line={clicked_line}")
            return True
        elif event.startswith('mouse_motion'):
            # Continue text selection during drag
            if self.selection_active:
                self.selection_end_line = clicked_line
                debug_widget("Panel", "mouse_drag_selection", f"line={clicked_line}")
                return True
        elif event.startswith('mouse_release'):
            # End text selection
            if self.selection_active:
                self.selection_end_line = clicked_line
                debug_widget("Panel", "mouse_selection_end", f"line={clicked_line}")
            return True
        
        return False
    
    def get_display_width(self):
        """Get the actual display width of the panel content"""
        if not self.content:
            return self.width
        
        # Calculate the maximum display width of all content lines
        max_display_width = get_text_width(max(self.content, key=lambda x: get_text_width(str(x))))
        
        # Return the larger of: content width or panel width
        return max(max_display_width, self.width)