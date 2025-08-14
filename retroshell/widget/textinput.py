"""
TextInput widget for RetroShell
"""
from typing import List
from .widget import Widget


class TextInput(Widget):
    """Text input widget"""
    
    def __init__(self, placeholder="", max_length=100, **kwargs):
        super().__init__(**kwargs)
        self.text = ""
        self.placeholder = placeholder
        self.max_length = max_length
        self.cursor_pos = 0
        
        # Text selection support
        self.selection_start = None
        self.selection_end = None
        self.selection_active = False
        
        # Mark as having explicit size if width/height were provided
        if 'width' in kwargs or 'height' in kwargs:
            self._explicit_size = True
    
    def render(self) -> List[str]:
        """Render text input"""
        if not self.visible:
            return []
        
        lines = []
        
        # Display text or placeholder
        display_text = self.text if self.text else self.placeholder
        
        # Top border
        lines.append("┌" + "─" * (self.width - 2) + "┐")
        
        # Text content with selection highlighting
        content = display_text[:self.width - 2]  # Fit within borders
        
        # Apply selection highlighting if active
        if self.selection_active and self.selection_start is not None and self.selection_end is not None and self.text:
            start = min(self.selection_start, self.selection_end)
            end = max(self.selection_start, self.selection_end)
            
            # Build content with ANSI selection colors
            styled_content = ""
            for i, char in enumerate(content):
                if start <= i < end:
                    # Character is selected - highlight with blue background
                    styled_content += f"\x1b[44;255m{char}\x1b[0m"
                else:
                    styled_content += char
            content = styled_content
        elif self.focused and len(content) < self.width - 2 and not self.selection_active:
            # Add cursor only when not selecting
            cursor_content = content[:self.cursor_pos] + "█" + content[self.cursor_pos:]
            content = cursor_content
        
        content = content.ljust(self.width - 2)  # Pad with spaces
        lines.append("│" + content + "│")
        
        # Bottom border
        lines.append("└" + "─" * (self.width - 2) + "┘")
        
        return lines
    
    def handle_key(self, key: str) -> bool:
        """Handle text input with text selection support"""
        if not self.focused:
            return False
        
        # Handle text selection keys
        if key == 'shift+left':
            return self._handle_selection_left()
        elif key == 'shift+right':
            return self._handle_selection_right()
        elif key == 'ctrl+a':  # Select all
            return self._select_all()
        elif key == 'ctrl+y':  # Copy selection (Ctrl+Y instead of Ctrl+C)
            return self._copy_selection()
        elif key == 'escape':  # Clear selection
            return self._clear_selection()
        
        # Clear selection on any non-selection key
        if self.selection_active:
            self._clear_selection()
        
        if key == 'backspace':  # KeyParser returns 'backspace'
            if self.cursor_pos > 0:
                self.text = self.text[:self.cursor_pos - 1] + self.text[self.cursor_pos:]
                self.cursor_pos -= 1
            return True
        elif key == 'right':  # KeyParser returns 'right' for right arrow
            if self.cursor_pos < len(self.text):
                self.cursor_pos += 1
            return True
        elif key == 'left':  # KeyParser returns 'left' for left arrow
            if self.cursor_pos > 0:
                self.cursor_pos -= 1
            return True
        elif key == 'space':  # KeyParser returns 'space' for space character
            if len(self.text) < self.max_length:
                self.text = self.text[:self.cursor_pos] + ' ' + self.text[self.cursor_pos:]
                self.cursor_pos += 1
            return True
        elif len(key) == 1 and ord(key) >= 32:  # Regular printable characters
            if len(self.text) < self.max_length:
                self.text = self.text[:self.cursor_pos] + key + self.text[self.cursor_pos:]
                self.cursor_pos += 1
            return True
        
        return False
    
    def _handle_selection_left(self) -> bool:
        """Handle Shift+Left for text selection"""
        if not self.selection_active:
            self.selection_start = self.cursor_pos
            self.selection_active = True
        
        if self.cursor_pos > 0:
            self.cursor_pos -= 1
            self.selection_end = self.cursor_pos
        return True
    
    def _handle_selection_right(self) -> bool:
        """Handle Shift+Right for text selection"""
        if not self.selection_active:
            self.selection_start = self.cursor_pos
            self.selection_active = True
        
        if self.cursor_pos < len(self.text):
            self.cursor_pos += 1
            self.selection_end = self.cursor_pos
        return True
    
    def _select_all(self) -> bool:
        """Select all text"""
        if self.text:
            self.selection_start = 0
            self.selection_end = len(self.text)
            self.selection_active = True
            self.cursor_pos = len(self.text)
        return True
    
    def _copy_selection(self) -> bool:
        """Copy selected text to clipboard"""
        if not self.selection_active or not self.text:
            return False
        
        start = min(self.selection_start, self.selection_end)
        end = max(self.selection_start, self.selection_end)
        selected_text = self.text[start:end]
        
        try:
            import subprocess
            import sys
            if sys.platform == "darwin":  # macOS
                subprocess.run(['pbcopy'], input=selected_text, text=True, check=True)
            elif sys.platform.startswith("linux"):  # Linux
                subprocess.run(['xclip', '-selection', 'clipboard'], input=selected_text, text=True, check=True)
        except Exception:
            pass  # Fail silently if clipboard access fails
            
        return True
    
    def _clear_selection(self) -> bool:
        """Clear text selection"""
        self.selection_active = False
        self.selection_start = None
        self.selection_end = None
        return True
    
    def handle_mouse(self, x: int, y: int, event: str) -> bool:
        """Handle mouse events for text selection and cursor positioning"""
        if not self.focused:
            return False
        
        # Convert screen coordinates to content coordinates
        content_x = x - self.x - 1  # Account for border
        content_y = y - self.y - 1  # Account for border
        
        # Check if click is within text input bounds
        if not (0 <= content_x < self.width - 2 and content_y == 0):  # TextInput is single line
            return False
        
        # Calculate cursor position from click position
        clicked_pos = min(content_x, len(self.text))
        
        try:
            from ..utils.debug import debug_widget
            debug_widget("TextInput", "handle_mouse", f"event={event}, clicked_pos={clicked_pos}")
        except:
            pass
        
        if event.startswith('mouse_press'):
            # Position cursor and start selection
            self.cursor_pos = clicked_pos
            self.selection_start = clicked_pos
            self.selection_end = clicked_pos
            self.selection_active = True
            return True
        elif event.startswith('mouse_motion'):
            # Continue text selection during drag
            if self.selection_active:
                self.selection_end = clicked_pos
                self.cursor_pos = clicked_pos
                try:
                    from ..utils.debug import debug_widget
                    debug_widget("TextInput", "drag_selection", f"start={self.selection_start}, end={self.selection_end}")
                except:
                    pass
                return True
        elif event.startswith('mouse_release'):
            # End text selection
            if self.selection_active:
                self.selection_end = clicked_pos
                # Clear selection if start == end (just a click)
                if self.selection_start == self.selection_end:
                    self._clear_selection()
            return True
        
        return False