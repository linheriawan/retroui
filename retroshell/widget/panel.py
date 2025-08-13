"""
Panel widget for RetroShell
"""
from typing import List, Optional
from .widget import Widget


class Panel(Widget):
    """Container widget with border"""
    
    def __init__(self, x=0, y=0, width=20, height=10, title="", border=True, content=None, **kwargs):
        super().__init__(x, y, width, height, **kwargs)
        self.title = title
        self.border = border
        self.content = content or []  # List of strings for panel content
        self.content_x = x + (1 if border else 0)
        self.content_y = y + (1 if border else 0)
        self.content_width = width - (2 if border else 0)
        self.content_height = height - (2 if border else 0)
        
        # Mark as having explicit size if dimensions were provided
        if width != 20 or height != 10:
            self._explicit_size = True
    
    def render(self) -> List[str]:
        """Render panel with clean Textual-style appearance"""
        if not self.visible:
            return []
        
        # Textual-style clean colors
        bg_color = self.style.get('bg_color', '100')   # Dark gray background  
        fg_color = self.style.get('fg_color', '97')    # Bright white text
        title_bg = '104'  # Light blue for title
        
        lines = []
        
        for i in range(self.height):
            if i == 0 and self.title:
                # Title line - centered with different background
                title_padding = (self.width - len(self.title)) // 2
                left_pad = " " * title_padding
                right_pad = " " * (self.width - len(self.title) - title_padding)
                title_line = left_pad + self.title + right_pad
                line = f"\033[{title_bg};30m{title_line}\033[0m"  # Dark text on light blue
            else:
                # Content line
                content_line_index = i - (1 if self.title else 0)  # Adjust for title
                
                if (hasattr(self, 'content') and self.content and 
                    content_line_index < len(self.content)):
                    # Line with content - pad to full width
                    content_text = str(self.content[content_line_index])
                    if len(content_text) > self.width:
                        content_text = content_text[:self.width]
                    else:
                        content_text = content_text.ljust(self.width)
                    
                    line = f"\033[{bg_color};{fg_color}m{content_text}\033[0m"
                else:
                    # Empty line with background
                    line = f"\033[{bg_color}m{' ' * self.width}\033[0m"
            
            lines.append(line)
        
        return lines