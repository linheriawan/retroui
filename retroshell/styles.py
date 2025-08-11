"""
CSS-like styling system for RetroShell
"""
import json
import yaml
from typing import Dict, Any, Optional, Union
from pathlib import Path


class StyleSheet:
    """CSS-like stylesheet for widget styling"""
    
    def __init__(self):
        self.styles: Dict[str, Dict[str, Any]] = {}
        self.themes: Dict[str, Dict[str, Any]] = {}
        self.current_theme = "default"
    
    def add_rule(self, selector: str, properties: Dict[str, Any]):
        """Add a style rule (like CSS selector)"""
        self.styles[selector] = properties
    
    def get_style(self, widget_type: str, widget_class: Optional[str] = None, 
                  widget_id: Optional[str] = None) -> Dict[str, Any]:
        """Get computed style for widget (CSS-like cascade)"""
        computed = {}
        
        # Apply theme defaults first
        if self.current_theme in self.themes:
            theme = self.themes[self.current_theme]
            if 'defaults' in theme:
                computed.update(theme['defaults'])
        
        # Apply type selector (e.g., "Button")
        if widget_type in self.styles:
            computed.update(self.styles[widget_type])
        
        # Apply class selector (e.g., ".primary")
        if widget_class and f".{widget_class}" in self.styles:
            computed.update(self.styles[f".{widget_class}"])
        
        # Apply ID selector (e.g., "#submit-btn")
        if widget_id and f"#{widget_id}" in self.styles:
            computed.update(self.styles[f"#{widget_id}"])
        
        return computed
    
    def load_from_dict(self, config: Dict[str, Any]):
        """Load styles from dictionary"""
        if 'themes' in config:
            self.themes.update(config['themes'])
        
        if 'styles' in config:
            self.styles.update(config['styles'])
        
        if 'current_theme' in config:
            self.current_theme = config['current_theme']
    
    def load_from_file(self, file_path: Union[str, Path]):
        """Load styles from YAML or JSON file"""
        file_path = Path(file_path)
        
        with open(file_path, 'r', encoding='utf-8') as f:
            if file_path.suffix.lower() in ['.yml', '.yaml']:
                config = yaml.safe_load(f)
            else:
                config = json.load(f)
        
        self.load_from_dict(config)
    
    def set_theme(self, theme_name: str):
        """Switch to a different theme"""
        if theme_name in self.themes:
            self.current_theme = theme_name
        else:
            raise ValueError(f"Theme '{theme_name}' not found")


class StyledWidget:
    """Mixin for widgets with CSS-like styling"""
    
    def __init__(self, widget_class: Optional[str] = None, 
                 widget_id: Optional[str] = None, **kwargs):
        self.widget_class = widget_class
        self.widget_id = widget_id
        self._stylesheet: Optional[StyleSheet] = None
        super().__init__(**kwargs)
    
    def set_stylesheet(self, stylesheet: StyleSheet):
        """Set stylesheet for this widget"""
        self._stylesheet = stylesheet
        self._update_style_from_sheet()
    
    def _update_style_from_sheet(self):
        """Update widget style from stylesheet"""
        if not self._stylesheet:
            return
        
        widget_type = self.__class__.__name__
        computed_style = self._stylesheet.get_style(
            widget_type, self.widget_class, self.widget_id
        )
        
        # Apply computed style to widget
        if hasattr(self, 'style'):
            self.style.update(computed_style)
        
        # Apply layout properties
        for prop in ['width', 'height', 'border_style']:
            if prop in computed_style:
                setattr(self, prop, computed_style[prop])


def create_default_stylesheet() -> StyleSheet:
    """Create default stylesheet with common styles"""
    sheet = StyleSheet()
    
    # Default theme
    sheet.themes['default'] = {
        'defaults': {
            'fg_color': '37',  # White
            'bg_color': '40',  # Black
            'border_color': '32',  # Green
        }
    }
    
    # Retro theme
    sheet.themes['retro'] = {
        'defaults': {
            'fg_color': '32',  # Green text
            'bg_color': '40',  # Black background
            'border_color': '32',  # Green border
        }
    }
    
    # Cyberpunk theme
    sheet.themes['cyberpunk'] = {
        'defaults': {
            'fg_color': '36',  # Cyan text
            'bg_color': '40',  # Black background  
            'border_color': '35',  # Magenta border
        }
    }
    
    # Widget type styles
    sheet.styles['Button'] = {
        'border_style': 'double',
        'bg_color': '44',  # Blue
        'focus_color': '43',  # Yellow
        'press_color': '41',  # Red
    }
    
    sheet.styles['Panel'] = {
        'border_color': '36',  # Cyan
    }
    
    sheet.styles['TextInput'] = {
        'bg_color': '40',  # Black
        'fg_color': '37',  # White
        'border_color': '33',  # Yellow
    }
    
    # CSS classes
    sheet.styles['.primary'] = {
        'bg_color': '44',  # Blue
        'border_color': '34',  # Blue border
    }
    
    sheet.styles['.danger'] = {
        'bg_color': '41',  # Red
        'border_color': '31',  # Red border
    }
    
    sheet.styles['.success'] = {
        'bg_color': '42',  # Green
        'border_color': '32',  # Green border
    }
    
    return sheet


# Color constants for easier use
class Colors:
    """ANSI color constants"""
    
    # Foreground colors
    BLACK = '30'
    RED = '31'
    GREEN = '32'
    YELLOW = '33'
    BLUE = '34'
    MAGENTA = '35'
    CYAN = '36'
    WHITE = '37'
    
    # Background colors
    BG_BLACK = '40'
    BG_RED = '41'
    BG_GREEN = '42'
    BG_YELLOW = '43'
    BG_BLUE = '44'
    BG_MAGENTA = '45'
    BG_CYAN = '46'
    BG_WHITE = '47'
    
    # Bright colors
    BRIGHT_BLACK = '90'
    BRIGHT_RED = '91'
    BRIGHT_GREEN = '92'
    BRIGHT_YELLOW = '93'
    BRIGHT_BLUE = '94'
    BRIGHT_MAGENTA = '95'
    BRIGHT_CYAN = '96'
    BRIGHT_WHITE = '97'