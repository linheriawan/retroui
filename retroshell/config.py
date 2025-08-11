"""
Simple configuration system for RetroShell
"""
import json
import yaml
from pathlib import Path
from typing import Dict, Any, Optional


class RetroConfig:
    """Simple configuration loader and manager"""
    
    def __init__(self, config_data: Optional[Dict[str, Any]] = None):
        self.config = config_data or {}
        self._setup_defaults()
    
    def _setup_defaults(self):
        """Setup default configuration"""
        defaults = {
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
        
        # Merge with user config
        for key, value in defaults.items():
            if key not in self.config:
                self.config[key] = value
            elif isinstance(value, dict):
                self.config[key] = {**value, **self.config[key]}
    
    @classmethod
    def from_file(cls, file_path: str) -> 'RetroConfig':
        """Load configuration from YAML or JSON file"""
        path = Path(file_path)
        
        if not path.exists():
            return cls()
        
        with open(path, 'r', encoding='utf-8') as f:
            if path.suffix.lower() in ['.yml', '.yaml']:
                config_data = yaml.safe_load(f)
            else:
                config_data = json.load(f)
        
        return cls(config_data)
    
    @classmethod  
    def from_dict(cls, config_dict: Dict[str, Any]) -> 'RetroConfig':
        """Create config from dictionary"""
        return cls(config_dict)
    
    def get(self, key: str, default=None):
        """Get configuration value with dot notation (e.g., 'theme.colors.primary')"""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def get_widget_config(self, widget_type: str) -> Dict[str, Any]:
        """Get configuration for specific widget type"""
        widget_config = self.config.get('widgets', {}).get(widget_type, {})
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
        return self.config.get('layout', {})