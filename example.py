#!/usr/bin/env python3
"""
RetroShell Zero-Dependency Example
Demonstrates the complete terminal UI library without any external dependencies.
"""

from retroshell import RetroApp, Panel, Button, TextInput
from retroshell.config import RetroConfig


class DemoApp(RetroApp):
    """Demo application showcasing RetroShell features"""
    
    def __init__(self):
        # Create configuration for styling
        config = RetroConfig.from_dict({
            'theme': {
                'name': 'retro',
                'colors': {
                    'primary': '#00ff00',    # Bright green
                    'secondary': '#ffff00',  # Bright yellow
                    'border': '#00ffff',     # Cyan
                    'text': '#ffffff',       # White
                    'bg': '#000080'          # Dark blue
                }
            },
            'widgets': {
                'Panel': {
                    'bg_color': '#000080',   # Dark blue background
                    'border_color': '#00ffff',  # Cyan border
                    'fg_color': '#ffffff'    # White text
                },
                'Button': {
                    'bg_color': '#00ff00',   # Green background
                    'fg_color': '#000000',   # Black text
                    'focused_bg_color': '#ffff00',  # Yellow when focused
                    'focused_fg_color': '#000000'   # Black text when focused
                },
                'TextInput': {
                    'bg_color': '#ffffff',   # White background
                    'fg_color': '#000000',   # Black text
                    'focused_bg_color': '#ffff00',  # Yellow when focused
                    'focused_fg_color': '#000000'   # Black text when focused
                }
            },
            'layout': {
                'direction': 'vertical',
                'gap': 1,
                'padding': 2
            }
        })
        
        super().__init__(config=config, use_flow_layout=True)
        
        # State
        self.click_count = 0
        self.last_key = "None"
        
        # Setup UI
        self.setup_ui()
        
        # Custom key handler
        self.on_key_press = self.handle_custom_keys
    
    def setup_ui(self):
        """Create the user interface"""
        
        # Title panel
        title_panel = Panel(title="🚀 RetroShell Demo - Zero Dependencies!", border=True)
        title_panel.width = 70
        title_panel.height = 5
        
        # Add some content to title panel
        title_content = [
            "Welcome to RetroShell!",
            "✅ No external dependencies",
            "✅ Pure Python terminal control", 
            "✅ Rich/Textual-inspired features"
        ]
        title_panel.content = title_content
        self.add_widget(title_panel)
        
        # Info panel
        info_panel = Panel(title="Terminal Info", border=True)
        info_panel.width = 50
        info_panel.height = 6
        self.info_panel = info_panel  # Keep reference for updates
        self.add_widget(info_panel)
        
        # Button container
        button_container = self.create_container(direction="horizontal", gap=3)
        
        # Action buttons
        click_button = Button("Click Me!", on_click=self.on_click_button)
        click_button.width = 15
        self.add_widget(click_button, container=button_container)
        
        clear_button = Button("Clear Input", on_click=self.on_clear_input)
        clear_button.width = 15
        self.add_widget(clear_button, container=button_container)
        
        quit_button = Button("Quit (ESC)", on_click=lambda b: self.quit())
        quit_button.width = 15
        self.add_widget(quit_button, container=button_container)
        
        # Text input
        text_input = TextInput(placeholder="Type something here...")
        text_input.width = 50
        self.text_input = text_input  # Keep reference
        self.add_widget(text_input)
        
        # Status panel
        status_panel = Panel(title="Status & Controls", border=True)
        status_panel.width = 70
        status_panel.height = 8
        self.status_panel = status_panel  # Keep reference for updates
        self.add_widget(status_panel)
        
        # Update info displays
        self.update_displays()
    
    def update_displays(self):
        """Update dynamic content in panels"""
        # Update terminal info
        color_system = self.terminal.color_profile.color_system.name
        info_content = [
            f"Terminal Size: {self.terminal.width}x{self.terminal.height}",
            f"Color System: {color_system}",
            f"Focused Widget: {self.focused_widget.__class__.__name__ if self.focused_widget else 'None'}",
            f"Click Count: {self.click_count}",
            f"Last Key: {self.last_key}"
        ]
        self.info_panel.content = info_content
        
        # Update status
        status_content = [
            "🎮 Controls:",
            "  TAB        - Navigate between widgets",
            "  ENTER      - Activate focused button",
            "  ESC        - Quit application",
            "  Arrow Keys - Navigate (in text input)",
            f"  Text Input: '{self.text_input.text}'"
        ]
        self.status_panel.content = status_content
    
    def on_click_button(self, button):
        """Handle click button press"""
        self.click_count += 1
        button.text = f"Clicked {self.click_count}x!"
        self.update_displays()
        
        # Revert button text after 2 seconds (simulated)
        # In a real app, you might use a timer
    
    def on_clear_input(self, button):
        """Handle clear input button"""
        self.text_input.text = ""
        self.text_input.cursor_pos = 0
        self.update_displays()
    
    def handle_custom_keys(self, key: str) -> bool:
        """Handle custom key presses"""
        self.last_key = repr(key)
        self.update_displays()
        
        # Handle special keys
        if key == 'f1':
            # Show help
            return True
        elif key.startswith('f'):
            # Function keys
            return True
        
        return False  # Let other handlers process the key
    
    def handle_resize(self, width: int, height: int):
        """Handle terminal resize"""
        super().handle_resize(width, height)
        self.update_displays()


def main():
    """Main entry point"""
    print("🚀 Starting RetroShell Zero-Dependency Demo...")
    print("=" * 50)
    print("Features:")
    print("✅ Zero external dependencies")
    print("✅ Rich/Textual-inspired terminal control")
    print("✅ ANSI escape sequences from Rich")
    print("✅ Key parsing from Textual")
    print("✅ RGB to ANSI color conversion")
    print("✅ Live display with threading")
    print("✅ Proper alternate screen handling")
    print()
    print("Controls:")
    print("  TAB        - Navigate widgets")
    print("  ENTER      - Activate buttons")  
    print("  ESC/Ctrl+C - Exit")
    print("  Arrow Keys - Text input navigation")
    print()
    print("Starting in 2 seconds...")
    
    import time
    time.sleep(2)
    
    # Create and run the demo app
    app = DemoApp()
    
    try:
        app.run()
    except KeyboardInterrupt:
        print("\n👋 Demo exited. Thanks for trying RetroShell!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("\n🎉 RetroShell Demo Complete!")
        print("Zero dependencies ✅ Pure Python ✅ Terminal Control ✅")


if __name__ == "__main__":
    main()