#!/usr/bin/env python3
"""
RetroShell Layout Example
Implements Rich-style layout with proper area positioning
"""

from retroshell.layout import Layout, Widget, Panel, Button, TextInput
from retroshell.config.loader import RetroConfigCompat as RetroConfig


def main():
    """Main entry point demonstrating Rich-style layout"""
    layout = Layout()
    
    # Configuration
    config = RetroConfig.from_dict({
        'widgets': {
            'Panel': {
                'bg_color': '235',     # Very dark gray
                'fg_color': '97'       # Bright white text
            },
            'Button': {
                'bg_color': '47',      # Light gray
                'fg_color': '30',      # Black text
                'focus_color': '44;97' # Blue bg, white text
            }
        }
    })
    
    # Create widgets
    header_text = Widget.text("""🚀 RetroShell Layout Demo 🚀 
🚀 test with multi lines and with very long sentence that i hope can be trim using ellipsis""", color="white")
    header_button = Widget.button("Header Btn")
    
    # Sidebar buttons
    sidebar_button1 = Widget.button("Sidebar 1")
    sidebar_button2 = Widget.button("Sidebar 2") 
    sidebar_button3 = Widget.button("Sidebar 3")
    
    # Main content area - scrollable container with text selection
    scrollable_container = Widget.container(
        content=[
            "Welcome to RetroShell!",
            "",
            """This demonstrates Rich-style layout:
            i hope this 3 quote works, and this widget should be taking over terminal scroll to be applied here
            """,
            "✅ Header area (fixed height)",
            "✅ Main area with sidebar + body", 
            "✅ Footer area (fixed height)",
            "",
            "Navigation:",
            "• TAB - Navigate between widgets",
            "• ENTER - Activate focused widget",
            "• UP/DOWN arrows - Scroll this container", 
            "• Shift+UP/DOWN - Text selection",
            "• Ctrl+A - Select all text",
            "• Ctrl+Y - Copy selection",
            "• ESC - Clear selection or exit",
            "",
            "The layout automatically adapts to",
            "terminal resize and maintains proper",
            "proportions between areas.",
            "",
            "This container is focusable and scrollable!",
            "You can scroll through this content.",
            "Try selecting text with Shift+arrows."
        ],
        scrollable=True,
        title="Main Content Area",
        width=30, height=10
    )
    # Mark it so layout will override the size
    scrollable_container._explicit_size = False
    
    # Interactive elements in content area - let layout calculate sizes
    content_text = Widget.text("Input Section:", color="white")
    content_input = TextInput(placeholder="Type something here...", width=15, height=1)
    content_input._explicit_size = False
    content_button = Widget.button("Submit")
    
    # Footer buttons
    footer_button1 = Widget.button("Help")
    footer_button2 = Widget.button("Exit")
    
    # Configuration will be applied automatically by layout.arrange()
    
    # Rich-style layout arrangement
    # Create header container (fixed height)
    header = layout.container([header_text, header_button], 
                            gap="2px", direction="horizontal", 
                            weight="top most")
    
    # Create sidebar
    sidebar = layout.container([sidebar_button1, sidebar_button2, sidebar_button3], 
                             gap="2px", direction="vertical", 
                             weight="center left")
    
    # Create main content body with interactive elements
    content_interactive = layout.container([content_text, content_input, content_button], 
                                         gap="2px", direction="horizontal", 
                                         weight="bottom center")
    
    main_body = layout.container([scrollable_container, content_interactive], 
                               gap="2px", direction="vertical", 
                               weight="center center")
    
    # Create main area (sidebar + body)
    main_area = layout.container([sidebar, main_body], 
                               gap="2px", direction="horizontal", 
                               weight="center center")
    
    # Create footer (fixed height)
    footer = layout.container([footer_button1, footer_button2], 
                            gap="2px", direction="horizontal", 
                            weight="bottom most")
    
    # Arrange the complete layout with automatic config integration
    layout.arrange([header, main_area, footer], gap="1px", direction="vertical", config=config)
    
    # Start the application - one simple call!
    try:
        print("Starting RetroShell fullscreen app... Press ESC or Ctrl+C to exit.")
        layout.start()
        # Normal exit
        print("🔄 Terminal restored to normal mode")
    except KeyboardInterrupt:
        print("🔄 Terminal restored to normal mode")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        print("🔄 Terminal restored to normal mode")


if __name__ == "__main__":
    main()