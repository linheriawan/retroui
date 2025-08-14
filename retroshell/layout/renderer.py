"""
Layout renderer for fullscreen terminal applications
Inspired by Rich's Live and Layout rendering system
"""
import os
import sys
from typing import Optional


class LayoutRenderer:
    """Handles fullscreen rendering of layouts with terminal resize support"""
    
    def __init__(self, layout):
        self.layout = layout
        self.width = 182
        self.height = 44
        self.bg_color = '235'  # Very dark gray
        self._last_size = (self.width, self.height)
        
    def update_terminal_size(self):
        """Update terminal dimensions and detect resize"""
        try:
            size = os.get_terminal_size()
            new_width = size.columns
            new_height = size.lines
            
            # Check if size changed
            current_size = (new_width, new_height)
            size_changed = current_size != self._last_size
            
            self.width = new_width
            self.height = new_height
            self._last_size = current_size
            
            return size_changed
        except OSError:
            return False
    
    
    def set_background_color(self, color: str):
        """Set the background color for the renderer"""
        self.bg_color = color
    
    def render_fullscreen(self) -> str:
        """Render the layout for fullscreen terminal display"""
        # Update terminal size and recalculate layout
        self.update_terminal_size()
        
        # Always recalculate layout to handle dynamic content
        self.layout.calculate_layout(self.width, self.height)
        
        # Create a character-based screen buffer for precise positioning
        screen_buffer = []
        color_buffer = []  # Track colors separately
        for _ in range(self.height):
            screen_buffer.append([' '] * self.width)
            color_buffer.append([f'48;5;{self.bg_color}'] * self.width)  # Default background
        
        # Get all widgets and render them to the buffer
        all_widgets = self.layout.get_all_widgets()
        
        for widget in all_widgets:
            if not hasattr(widget, 'visible') or widget.visible:
                try:
                    widget_lines = widget.render()
                    for i, line in enumerate(widget_lines):
                        y_pos = widget.y + i
                        if 0 <= y_pos < self.height:
                            x_pos = widget.x
                            if 0 <= x_pos < self.width:
                                # Extract characters and colors from ANSI line
                                chars, colors = self._parse_ansi_line(line)
                                
                                # Place characters in the buffer accounting for emoji visual width
                                visual_x = 0  # Track visual column position
                                for j, char in enumerate(chars):
                                    char_x = x_pos + visual_x
                                    if char_x < self.width:
                                        screen_buffer[y_pos][char_x] = char
                                        if j < len(colors):
                                            color_buffer[y_pos][char_x] = colors[j]
                                        
                                        # Calculate visual width of this character
                                        char_visual_width = self._get_char_visual_width(char)
                                        visual_x += char_visual_width
                                        
                                        # For wide characters, skip the next buffer position
                                        if char_visual_width == 2 and char_x + 1 < self.width:
                                            screen_buffer[y_pos][char_x + 1] = ''  # Mark as occupied by wide char
                                    else:
                                        break
                                
                except Exception:
                    # Skip problematic widgets but continue rendering others
                    continue
        
        # Convert buffer to ANSI string with absolute cursor positioning
        result = []
        for y in range(self.height):
            # Move cursor to the beginning of the line
            result.append(f'\x1b[{y+1};1H')  # Move to row y+1, column 1 (1-indexed)
            
            current_color = None
            
            for x in range(self.width):
                char = screen_buffer[y][x]
                color = color_buffer[y][x]
                
                # Only add color codes when color changes
                if color != current_color:
                    if current_color is not None:
                        result.append('\x1b[0m')  # Reset
                    result.append(f'\x1b[{color}m')
                    current_color = color
                
                result.append(char)
            
            # Reset at end of line
            if current_color is not None:
                result.append('\x1b[0m')
        
        return ''.join(result)
    
    def _get_char_visual_width(self, char):
        """Get the visual width of a character in terminal columns"""
        from ..utils.display import get_char_width
        return get_char_width(char)
    
    def _parse_ansi_line(self, ansi_line: str) -> tuple:
        """Parse ANSI line into characters and colors"""
        import re
        
        chars = []
        colors = []
        current_color = f'48;5;{self.bg_color}'  # Default background
        
        # Find all ANSI sequences and text between them - handle both \x1b and \033
        ansi_pattern = re.compile(r'(?:\x1b|\033)\[[0-9;]*m')
        last_end = 0
        
        for match in ansi_pattern.finditer(ansi_line):
            # Add text before this ANSI sequence
            text = ansi_line[last_end:match.start()]
            for char in text:
                chars.append(char)
                colors.append(current_color)
            
            # Update current color from ANSI sequence
            ansi_sequence = match.group()
            # Handle both \x1b[ and \033[ formats
            if ansi_sequence.startswith('\x1b['):
                ansi_code = ansi_sequence[2:-1]  # Remove \x1b[ and m
            else:  # \033[
                ansi_code = ansi_sequence[2:-1]  # Remove \033[ and m
                
            if ansi_code == '0':
                current_color = f'48;5;{self.bg_color}'  # Reset to background
            elif ansi_code:
                current_color = ansi_code
            
            last_end = match.end()
        
        # Add remaining text after last ANSI sequence
        text = ansi_line[last_end:]
        for char in text:
            chars.append(char)
            colors.append(current_color)
        
        return chars, colors
    
    def _truncate_ansi_line(self, ansi_line: str, max_chars: int) -> str:
        """Truncate an ANSI-styled line to a maximum number of visible characters"""
        import re
        
        visible_count = 0
        result = ""
        ansi_pattern = re.compile(r'\x1b\[[0-9;]*m')
        i = 0
        
        while i < len(ansi_line) and visible_count < max_chars:
            # Check for ANSI escape sequence
            match = ansi_pattern.match(ansi_line, i)
            if match:
                # Add the ANSI sequence without counting characters
                result += match.group()
                i = match.end()
            else:
                # Add the visible character
                result += ansi_line[i]
                visible_count += 1
                i += 1
        
        return result
    
    def _extract_chars_from_ansi(self, ansi_text: str) -> str:
        """Extract visible characters from ANSI-styled text"""
        import re
        # Remove ANSI escape sequences but keep the characters
        ansi_escape = re.compile(r'\x1b\[[0-9;]*m')
        return ansi_escape.sub('', ansi_text)