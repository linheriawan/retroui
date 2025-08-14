"""
Unified configuration loader for RetroShell
Handles sequences, colors, themes, and general configuration
"""
import yaml
import json
import os
from typing import Dict, List, Any, Optional, Union, Tuple, Callable
from pathlib import Path
from enum import IntEnum
import os
import sys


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
    """Represents a color with various formats and conversion capabilities"""
    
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
    
    def to_ansi(self, color_system: ColorSystem = None, background: bool = False) -> str:
        """Convert to ANSI escape sequence"""
        if color_system is None:
            color_system = ColorSystem.STANDARD
            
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


class ConfigLoader:
    """Unified configuration loader for all RetroShell configs"""
    
    def __init__(self):
        self._sequences = None
        self._colors = None  
        self._themes = None
        self._config = None
        self._retro_config = None
        self._color_profile = None
        self.config_dir = Path(__file__).parent
        self.load_all()
    
    def load_all(self):
        """Load all configuration files"""
        self.load_sequences()
        self.load_colors()
        self.load_themes()
        self.load_config()
        self._setup_retro_config()
        self._setup_color_profile()
    
    def _load_yaml(self, filename: str) -> Dict[str, Any]:
        """Load a YAML file from the config directory"""
        file_path = self.config_dir / filename
        try:
            with open(file_path, 'r') as f:
                return yaml.safe_load(f) or {}
        except Exception as e:
            print(f"Warning: Failed to load {filename}: {e}")
            return {}
    
    def load_sequences(self):
        """Load terminal sequences configuration"""
        self._sequences = self._load_yaml('sequences.yaml')
    
    def load_colors(self):
        """Load color configuration"""
        self._colors = self._load_yaml('colors.yaml')
    
    def load_themes(self):
        """Load themes configuration"""
        # Check if themes.yaml exists, if not create basic structure
        themes_file = self.config_dir / 'themes.yaml'
        if not themes_file.exists():
            basic_themes = {
                'default': {
                    'widgets': {
                        'Panel': {'bg_color': '235', 'fg_color': '97'},
                        'Button': {'bg_color': '47', 'fg_color': '30'}
                    }
                }
            }
            with open(themes_file, 'w') as f:
                yaml.dump(basic_themes, f)
        
        self._themes = self._load_yaml('themes.yaml')
    
    def load_config(self):
        """Load general configuration"""
        # Load general app config with defaults
        self._config = {
            'theme': {
                'name': 'default',
                'colors': {
                    'primary': '44',     # Blue
                    'success': '42',     # Green  
                    'danger': '41',      # Red
                    'warning': '43',     # Yellow
                    'border': '36',      # Cyan
                    'text': '37',        # White
                    'bg': '40'           # Black
                }
            },
            'layout': {
                'direction': 'vertical',
                'gap': 1,
                'padding': 2
            },
            'widgets': {
                'Button': {
                    'border_style': 'double',
                    'height': 3
                },
                'Panel': {
                    'border': True
                },
                'TextInput': {
                    'height': 3
                }
            }
        }
    
    def _setup_retro_config(self):
        """Initialize RetroConfig-compatible interface"""
        self._retro_config = self
    
    def _setup_color_profile(self):
        """Initialize ColorProfile"""
        self._color_profile = ColorProfile()
    
    # Terminal Sequences API
    def get_sequence(self, name: str, **kwargs) -> str:
        """Get a terminal control sequence"""
        if not self._sequences:
            return ""
        
        # Handle nested paths like 'screen.clear_screen'
        parts = name.split('.')
        value = self._sequences
        
        for part in parts:
            if isinstance(value, dict) and part in value:
                value = value[part]
            else:
                raise KeyError(f"Unknown sequence: {name}")
        
        if isinstance(value, str) and kwargs:
            try:
                return value.format(**kwargs)
            except KeyError as e:
                raise ValueError(f"Missing parameter for sequence '{name}': {e}")
        
        return str(value)
    
    def get_key(self, name: str) -> str:
        """Get a key sequence"""
        if not self._sequences or 'keys' not in self._sequences:
            return ""
        
        keys = self._sequences['keys']
        if name not in keys:
            raise KeyError(f"Unknown key: {name}")
        
        return keys[name]
    
    def get_key_group(self, group_name: str) -> List[str]:
        """Get a list of key sequences for a group"""
        if not self._sequences or 'key_groups' not in self._sequences:
            return []
        
        key_groups = self._sequences['key_groups']
        if group_name not in key_groups:
            raise KeyError(f"Unknown key group: {group_name}")
        
        # Convert key names to actual sequences
        key_names = key_groups[group_name]
        return [self.get_key(key_name) for key_name in key_names]
    
    # Color API
    def get_color(self, name: str, palette: str = 'default') -> str:
        """Get a color value"""
        if not self._colors:
            return "7"  # Default to white
        
        # Handle nested paths like 'ansi.red' or 'extended.dark_gray'
        parts = name.split('.')
        value = self._colors
        
        for part in parts:
            if isinstance(value, dict) and part in value:
                value = value[part]
            else:
                # Try palette lookup
                if 'palettes' in self._colors and palette in self._colors['palettes']:
                    palette_colors = self._colors['palettes'][palette]
                    if name in palette_colors:
                        # Resolve palette reference
                        color_ref = palette_colors[name]
                        if color_ref.startswith(('ansi.', 'extended.', 'rgb.')):
                            return self.get_color(color_ref, palette)
                        return color_ref
                
                raise KeyError(f"Unknown color: {name}")
        
        return str(value)
    
    def get_palette(self, name: str = 'default') -> Dict[str, str]:
        """Get a color palette"""
        if not self._colors or 'palettes' not in self._colors:
            return {}
        
        if name not in self._colors['palettes']:
            raise KeyError(f"Unknown palette: {name}")
        
        return self._colors['palettes'][name]
    
    # Theme API
    def get_theme(self, name: str = 'default') -> Dict[str, Any]:
        """Get a theme configuration"""
        if not self._themes:
            return {}
        
        if name not in self._themes:
            raise KeyError(f"Unknown theme: {name}")
        
        return self._themes[name]
    
    # RetroConfig-compatible methods
    def get(self, key: str, default=None):
        """Get configuration value with dot notation (e.g., 'theme.colors.primary')"""
        keys = key.split('.')
        value = self._config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def get_widget_config(self, widget_type: str) -> Dict[str, Any]:
        """Get configuration for specific widget type"""
        widget_config = self._config.get('widgets', {}).get(widget_type, {})
        return widget_config
    
    def get_theme_color(self, color_name: str) -> str:
        """Get theme color by name"""
        return self.get(f'theme.colors.{color_name}', '37')
    
    def apply_to_widget(self, widget, widget_type: str):
        """Apply configuration to widget"""
        widget_config = self.get_widget_config(widget_type)
        
        # Apply theme colors to style first (lower priority)
        if hasattr(widget, 'style'):
            theme_color_map = {
                'fg_color': self.get_theme_color('text'),
                'bg_color': self.get_theme_color('primary'),
                'border_color': self.get_theme_color('border'),
                'focus_color': self.get_theme_color('warning'),
                'press_color': self.get_theme_color('danger')
            }
            widget.style.update(theme_color_map)
        
        # Apply widget-specific settings (higher priority - overrides theme)
        for key, value in widget_config.items():
            if hasattr(widget, key):
                setattr(widget, key, value)
            elif hasattr(widget, 'style') and key in widget.style:
                # Apply to style if it's a style property
                widget.style[key] = value
    
    def get_layout_config(self) -> Dict[str, Any]:
        """Get layout configuration"""
        return self._config.get('layout', {})
    
    # ColorProfile-compatible methods
    def get_color_profile(self) -> ColorProfile:
        """Get the color profile"""
        return self._color_profile
    
    def style_text(self, text: str, fg_color: Optional[Union[str, Color]] = None,
                   bg_color: Optional[Union[str, Color]] = None,
                   bold: bool = False, italic: bool = False,
                   underline: bool = False) -> str:
        """Style text with colors"""
        return self._color_profile.style_text(text, fg_color, bg_color, bold, italic, underline)


# Global config loader instance
_config_loader = None

def get_config_loader() -> ConfigLoader:
    """Get the global config loader instance"""
    global _config_loader
    if _config_loader is None:
        _config_loader = ConfigLoader()
    return _config_loader


# Convenience functions for sequences
def seq(name: str, **kwargs) -> str:
    """Get a terminal sequence"""
    return get_config_loader().get_sequence(name, **kwargs)

def apply_sec(name: str, **kwargs):
    s=get_config_loader().get_sequence(name, **kwargs)
    sys.stdout.write(s)
    
def flush_sec():
    sys.stdout.flush()

def key(name: str) -> str:
    """Get a key sequence"""
    return get_config_loader().get_key(name)

def keys(group_name: str) -> List[str]:
    """Get a key group"""
    return get_config_loader().get_key_group(group_name)


# Convenience functions for colors
def color(name: str, palette: str = 'default') -> str:
    """Get a color value"""
    return get_config_loader().get_color(name, palette)

def colors(palette_name: str = 'default') -> Dict[str, str]:
    """Get a color palette"""
    return get_config_loader().get_palette(palette_name)

def palette(name: str = 'default') -> Dict[str, str]:
    """Alias for colors()"""
    return colors(name)


# Convenience functions for themes
def theme(name: str = 'default') -> Dict[str, Any]:
    """Get a theme"""
    return get_config_loader().get_theme(name)

def themes() -> Dict[str, Any]:
    """Get all themes"""
    loader = get_config_loader()
    return loader._themes or {}


# General config
def config() -> Dict[str, Any]:
    """Get general configuration"""
    loader = get_config_loader()
    return loader._config or {}

def get_config() -> ConfigLoader:
    """Get the config loader instance"""
    return get_config_loader()

# RetroConfig compatibility class
class RetroConfigCompat:
    """Backward compatibility wrapper for RetroConfig"""
    
    def __init__(self, config_data=None):
        self.loader = get_config_loader()
        if config_data:
            # Merge provided config with existing config
            self.loader._config.update(config_data)
    
    @classmethod
    def from_dict(cls, config_dict):
        """Create config from dictionary - backward compatibility"""
        return cls(config_dict)
    
    @classmethod
    def from_file(cls, file_path):
        """Load configuration from YAML or JSON file"""
        import json
        from pathlib import Path
        
        path = Path(file_path)
        if not path.exists():
            return cls()
        
        with open(path, 'r', encoding='utf-8') as f:
            if path.suffix.lower() in ['.yml', '.yaml']:
                config_data = yaml.safe_load(f)
            else:
                config_data = json.load(f)
        
        return cls(config_data)
    
    def get(self, key, default=None):
        """Get configuration value with dot notation"""
        return self.loader.get(key, default)
    
    def get_widget_config(self, widget_type):
        """Get configuration for specific widget type"""
        return self.loader.get_widget_config(widget_type)
    
    def get_theme_color(self, color_name):
        """Get theme color by name"""
        return self.loader.get_theme_color(color_name)
    
    def apply_to_widget(self, widget, widget_type):
        """Apply configuration to widget"""
        return self.loader.apply_to_widget(widget, widget_type)
    
    def get_layout_config(self):
        """Get layout configuration"""
        return self.loader.get_layout_config()


# RetroConfig convenience functions
def retro_config() -> ConfigLoader:
    """Get RetroConfig-compatible instance"""
    return get_config_loader()

# ColorProfile convenience functions  
def get_color_profile() -> ColorProfile:
    """Get the global color profile"""
    return get_config_loader().get_color_profile()

def style_text(text: str, fg_color: Optional[Union[str, Color]] = None,
               bg_color: Optional[Union[str, Color]] = None,
               bold: bool = False, italic: bool = False,
               underline: bool = False) -> str:
    """Convenience function to style text with colors"""
    return get_config_loader().style_text(text, fg_color, bg_color, bold, italic, underline)