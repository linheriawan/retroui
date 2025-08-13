#!/usr/bin/env python3
"""
Debug Layout - Show actual widget positions and dimensions
"""

from retroshell.layout import Layout, Widget, Panel, Button, TextInput
from retroshell.config import RetroConfig
import os

def debug_widget_info(widget, name="Widget"):
    """Print widget position and size info"""
    print(f"{name}:")
    print(f"  Position: x={widget.x}, y={widget.y}")
    print(f"  Size: width={widget.width}, height={widget.height}")
    print(f"  Visible: {widget.visible}")
    if hasattr(widget, '_explicit_size'):
        print(f"  Explicit size: {widget._explicit_size}")
    print()

def debug_container_info(container, name="Container"):
    """Print container calculation info"""
    print(f"{name}:")
    print(f"  Calculated position: x={container.calculated_x}, y={container.calculated_y}")
    print(f"  Calculated size: width={container.calculated_width}, height={container.calculated_height}")
    print(f"  Direction: {container.direction}")
    print(f"  Weight: {container.weight}")
    print(f"  Widgets count: {len(container.widgets)}")
    print()

def main():
    """Debug the layout calculations"""
    # Get terminal size
    try:
        size = os.get_terminal_size()
        terminal_width = size.columns
        terminal_height = size.lines
    except OSError:
        terminal_width = 80
        terminal_height = 24
    
    print(f"Terminal Size: {terminal_width}x{terminal_height}")
    print("=" * 50)
    
    # Create the same layout as example.py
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
    
    # Create widgets exactly as in example.py
    header_text = Widget.text("🚀 RetroShell Layout Demo", color="white")
    header_button = Widget.button("Header Btn")
    
    # Sidebar buttons
    sidebar_button1 = Widget.button("Sidebar 1")
    sidebar_button2 = Widget.button("Sidebar 2") 
    sidebar_button3 = Widget.button("Sidebar 3")
    
    # Main content area
    scrollable_container = Panel(
        x=0, y=0, width=30, height=10, 
        title="Main Content Area",
        content=["Welcome to RetroShell!", "This is debug content"]
    )
    scrollable_container._explicit_size = False
    
    # Interactive elements
    content_text = Widget.text("Input Section:", color="white")
    content_input = TextInput(placeholder="Type something here...", width=15, height=1)
    content_input._explicit_size = False
    content_button = Widget.button("Submit")
    
    # Footer buttons
    footer_button1 = Widget.button("Help")
    footer_button2 = Widget.button("Exit")
    
    # Create containers
    header = layout.container([header_text, header_button], 
                            gap="2px", direction="horizontal", 
                            weight="top most")
    
    sidebar = layout.container([sidebar_button1, sidebar_button2, sidebar_button3], 
                             gap="2px", direction="vertical", 
                             weight="center left")
    
    content_interactive = layout.container([content_text, content_input, content_button], 
                                         gap="2px", direction="horizontal", 
                                         weight="bottom center")
    
    main_body = layout.container([scrollable_container, content_interactive], 
                               gap="2px", direction="vertical", 
                               weight="center center")
    
    main_area = layout.container([sidebar, main_body], 
                               gap="2px", direction="horizontal", 
                               weight="center center")
    
    footer = layout.container([footer_button1, footer_button2], 
                            gap="2px", direction="horizontal", 
                            weight="bottom most")
    
    # Arrange and calculate layout
    layout.arrange([header, main_area, footer], gap="1px", direction="vertical", config=config)
    layout.calculate_layout(terminal_width, terminal_height)
    
    print("CONTAINER CALCULATIONS:")
    print("=" * 30)
    debug_container_info(header, "Header Container")
    debug_container_info(main_area, "Main Area Container")
    debug_container_info(sidebar, "Sidebar Container")
    debug_container_info(main_body, "Main Body Container")
    debug_container_info(footer, "Footer Container")
    
    print("WIDGET POSITIONS:")
    print("=" * 30)
    debug_widget_info(header_text, "Header Text")
    debug_widget_info(header_button, "Header Button")
    debug_widget_info(scrollable_container, "Main Panel (should fill main body)")
    debug_widget_info(sidebar_button1, "Sidebar Button 1")
    debug_widget_info(content_input, "Content Input")
    
    print("ANALYSIS:")
    print("=" * 30)
    print(f"Expected main panel width: {main_body.calculated_width}")
    print(f"Actual main panel width: {scrollable_container.width}")
    print(f"Main panel position: x={scrollable_container.x}")
    print(f"Terminal right edge: {terminal_width}")
    
    if scrollable_container.width != main_body.calculated_width:
        print("❌ PROBLEM: Panel is not filling container width!")
    else:
        print("✅ Panel width looks correct")
        
    if scrollable_container.x + scrollable_container.width < terminal_width - 10:
        print("❌ PROBLEM: Panel is not reaching near terminal right edge!")
    else:
        print("✅ Panel positioning looks correct")

if __name__ == "__main__":
    main()