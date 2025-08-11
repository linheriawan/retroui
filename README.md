# RetroShell

A minimal retro terminal UI library for Python with zero external dependencies.

## Features

- **Clean Terminal Handling**: Alternate screen mode with clean entry/exit
- **Responsive Layout**: Percentage-based positioning that survives terminal resize
- **Standard Widgets**: Panel, Button, TextInput with more coming
- **Zero Dependencies**: Uses only Python standard library
- **Easy Integration**: Simple library API for embedding in other applications

## Quick Start

```python
from retroshell import RetroApp, Panel, Button

def on_click(button):
    button.text = "Clicked!"

app = RetroApp()

# Create a panel (80% width, centered)
panel = Panel(title="My App", border=True)
app.add_widget(panel, x="10%", y="10%", width="80%", height="80%")

# Add a button
button = Button("Click Me!", on_click=on_click)
app.add_widget(button, x="20%", y="30%")

app.run()
```

## Widgets

- `Panel` - Container with optional border and title
- `Button` - Clickable button with callback support  
- `TextInput` - Text input field with cursor support

## Layout System

Supports flexible positioning:
- Percentages: `x="50%"`, `width="80%"`
- Pixels: `x="10px"`, `width="100px"`
- Center: `x="center"`
- Auto: `width="auto"` (keeps widget's natural size)

## Controls

- `Tab` / `Shift+Tab` - Navigate between focusable widgets
- `Enter` / `Space` - Activate focused widget
- `Esc` - Clear focus
- `Ctrl+C` - Exit application

## Example

Run the included example:
```bash
python example.py
```