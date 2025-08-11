"""
Color system with RGB to ANSI conversion inspired by Rich's color system
Provides intelligent color handling without external dependencies.
"""
import os
import sys
from typing import Tuple, Optional, Union
from enum import IntEnum


class ColorSystem(IntEnum):
    """Terminal color capability levels"""
    MONOCHROME = 1
    STANDARD = 4    # 16 colors
    EIGHT_BIT = 8   # 256 colors  
    TRUECOLOR = 24  # 16M colors (RGB)


# Standard 16 ANSI colors (foreground codes)
ANSI_16_COLORS = {
    "black": 30, "red": 31, "green": 32, "yellow": 33,
    "blue": 34, "magenta": 35, "cyan": 36, "white": 37,
    "bright_black": 90, "bright_red": 91, "bright_green": 92, "bright_yellow": 93,
    "bright_blue": 94, "bright_magenta": 95, "bright_cyan": 96, "bright_white": 97
}

# Background color codes (add 10 to foreground codes)
ANSI_16_BG_COLORS = {name: code + 10 for name, code in ANSI_16_COLORS.items()}

# Standard 16 color RGB values for approximation
ANSI_16_RGB = {
    "black": (0, 0, 0), "red": (128, 0, 0), "green": (0, 128, 0), "yellow": (128, 128, 0),
    "blue": (0, 0, 128), "magenta": (128, 0, 128), "cyan": (0, 128, 128), "white": (192, 192, 192),
    "bright_black": (128, 128, 128), "bright_red": (255, 0, 0), "bright_green": (0, 255, 0),
    "bright_yellow": (255, 255, 0), "bright_blue": (0, 0, 255), "bright_magenta": (255, 0, 255),
    "bright_cyan": (0, 255, 255), "bright_white": (255, 255, 255)
}

# 256-color palette (simplified version of xterm colors)
def _generate_256_palette() -> list[Tuple[int, int, int]]:
    """Generate 256-color palette like xterm"""
    colors = []
    
    # Standard 16 colors
    for name in ["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white",
                 "bright_black", "bright_red", "bright_green", "bright_yellow", 
                 "bright_blue", "bright_magenta", "bright_cyan", "bright_white"]:
        colors.append(ANSI_16_RGB[name])
    
    # 216 color cube (6x6x6)
    for r in range(6):
        for g in range(6):
            for b in range(6):
                colors.append((
                    0 if r == 0 else 55 + r * 40,
                    0 if g == 0 else 55 + g * 40, 
                    0 if b == 0 else 55 + b * 40
                ))
    
    # 24 grayscale colors
    for i in range(24):
        gray = 8 + i * 10
        colors.append((gray, gray, gray))
    
    return colors

PALETTE_256 = _generate_256_palette()


class Color:
    """Represents a color with various formats"""
    
    def __init__(self, color: Union[str, int, Tuple[int, int, int]]):
        self.original = color
        self.rgb: Optional[Tuple[int, int, int]] = None
        self.ansi_code: Optional[int] = None
        self.name: Optional[str] = None
        
        self._parse_color(color)
    
    def _parse_color(self, color: Union[str, int, Tuple[int, int, int]]):
        """Parse color into internal representation"""
        if isinstance(color, tuple) and len(color) == 3:
            # RGB tuple
            self.rgb = color
        elif isinstance(color, int):
            # ANSI color code
            self.ansi_code = color
        elif isinstance(color, str):
            if color.startswith('#'):
                # Hex color
                self.rgb = self._hex_to_rgb(color)
            elif color.startswith('rgb(') and color.endswith(')'):
                # RGB string
                rgb_str = color[4:-1]
                r, g, b = map(int, rgb_str.split(','))
                self.rgb = (r, g, b)
            elif color in ANSI_16_COLORS:
                # Named color
                self.name = color
                self.ansi_code = ANSI_16_COLORS[color]
                self.rgb = ANSI_16_RGB[color]
            elif color.isdigit():
                # ANSI code as string
                self.ansi_code = int(color)
            else:
                # Unknown, default to white
                self.name = "white"
                self.ansi_code = 37
                self.rgb = (255, 255, 255)
    
    def _hex_to_rgb(self, hex_color: str) -> Tuple[int, int, int]:
        """Convert hex color to RGB"""
        hex_color = hex_color.lstrip('#')
        if len(hex_color) == 3:
            # Short form like #f0f
            hex_color = ''.join(c*2 for c in hex_color)
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    def to_ansi(self, color_system: ColorSystem, background: bool = False) -> str:
        """Convert to ANSI escape sequence"""
        if color_system == ColorSystem.MONOCHROME:
            return ""
        
        if color_system == ColorSystem.TRUECOLOR and self.rgb:
            # True color RGB
            r, g, b = self.rgb
            prefix = "48" if background else "38"
            return f"\x1b[{prefix};2;{r};{g};{b}m"
        
        if color_system >= ColorSystem.EIGHT_BIT:
            # 256-color mode
            if self.rgb:
                color_index = self._rgb_to_256_color(self.rgb)
                prefix = "48" if background else "38"
                return f"\x1b[{prefix};5;{color_index}m"
        
        # Fallback to 16-color mode
        if self.ansi_code is not None:
            code = self.ansi_code
            if background:
                # Convert foreground to background code
                if 30 <= code <= 37:
                    code += 10  # 40-47
                elif 90 <= code <= 97:
                    code += 10  # 100-107
            return f"\x1b[{code}m"
        
        return ""
    
    def _rgb_to_256_color(self, rgb: Tuple[int, int, int]) -> int:
        """Find closest 256-color palette index"""
        r, g, b = rgb
        best_match = 0
        best_distance = float('inf')
        
        for i, (pr, pg, pb) in enumerate(PALETTE_256):
            distance = (r - pr) ** 2 + (g - pg) ** 2 + (b - pb) ** 2
            if distance < best_distance:
                best_distance = distance
                best_match = i
        
        return best_match


class ColorProfile:
    """Detect and manage terminal color capabilities"""
    
    def __init__(self):
        self.color_system = self._detect_color_system()
    
    def _detect_color_system(self) -> ColorSystem:
        """Detect terminal color capabilities"""
        # Check for common environment variables
        term = os.getenv('TERM', '').lower()
        colorterm = os.getenv('COLORTERM', '').lower()
        
        # Check for truecolor support
        if (colorterm in ('truecolor', '24bit') or 
            'truecolor' in term or 
            term.endswith('-direct')):
            return ColorSystem.TRUECOLOR
        
        # Check for 256-color support
        if ('256' in term or 
            colorterm == 'yes' or
            term in ('xterm-256color', 'screen-256color')):
            return ColorSystem.EIGHT_BIT
        
        # Check if terminal supports color at all
        if (term.startswith('xterm') or 
            term in ('screen', 'tmux') or
            os.getenv('COLORTERM') is not None):
            return ColorSystem.STANDARD
        
        # Conservative fallback
        return ColorSystem.MONOCHROME
    
    def style_text(self, text: str, fg_color: Optional[Union[str, Color]] = None, 
                   bg_color: Optional[Union[str, Color]] = None, 
                   bold: bool = False, italic: bool = False, 
                   underline: bool = False) -> str:
        """Apply color and style to text"""
        if self.color_system == ColorSystem.MONOCHROME:
            return text
        
        codes = []
        
        # Foreground color
        if fg_color:
            if not isinstance(fg_color, Color):
                fg_color = Color(fg_color)
            fg_code = fg_color.to_ansi(self.color_system, background=False)
            if fg_code:
                codes.append(fg_code[2:-1])  # Remove \x1b[ and m
        
        # Background color
        if bg_color:
            if not isinstance(bg_color, Color):
                bg_color = Color(bg_color)
            bg_code = bg_color.to_ansi(self.color_system, background=True)
            if bg_code:
                codes.append(bg_code[2:-1])  # Remove \x1b[ and m
        
        # Text styles
        if bold:
            codes.append("1")
        if italic:
            codes.append("3")
        if underline:
            codes.append("4")
        
        if not codes:
            return text
        
        # Combine codes and apply to text
        style_code = f"\x1b[{';'.join(codes)}m"
        reset_code = "\x1b[0m"
        
        return f"{style_code}{text}{reset_code}"


# Global color profile instance
_color_profile: Optional[ColorProfile] = None

def get_color_profile() -> ColorProfile:
    """Get the global color profile, creating it if needed"""
    global _color_profile
    if _color_profile is None:
        _color_profile = ColorProfile()
    return _color_profile


def style_text(text: str, fg_color: Optional[Union[str, Color]] = None,
               bg_color: Optional[Union[str, Color]] = None,
               bold: bool = False, italic: bool = False,
               underline: bool = False) -> str:
    """Convenience function to style text with colors"""
    return get_color_profile().style_text(text, fg_color, bg_color, bold, italic, underline)