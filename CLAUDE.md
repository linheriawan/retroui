# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

RetroShell is a minimal, zero-dependency retro terminal UI library for Python that provides clean, Textual-like terminal interfaces. The library uses copied mechanisms from Rich and Textual for reliable terminal control without external dependencies.

refer to textual and rich on how they make beautifull widget:
./kledge/textual <-- cloned textual github repo
./kledge/rich <-- cloned rich github repo

## Development Commands

### Installation and Setup
```bash
# Install in development mode (zero dependencies)
pip install -e .

# Run basic example
python3 example.py
```

### Testing and Development
```bash
# Test the terminal interface
python3 example.py
```

## Architecture Overview  

### expected **coding pattern** of example.py
```py
layout=Layout()

text=Widget.text("the text", size="10pt", color="white", style="bolder" )
button1=Widget.button("Label",
   color=dict( 
      normal=dict(bg="dark-green",tx="white"),
      selected=dict(bg="blue",tx="gray" )
   ) )

Header=layout.container([text,button], gap="2px", direction="horizontal", weight="top left")
Body=layout.container([SideBar,Content], gap="2px", direction="horizontal", weight="center center") 
layout.arrange([Header,Body,Footer], gap="2px", direction="vertical" )
```

### expected **Layout Trial** of example.py
- full width layout
┌───────────┬───────────────────────────────────┐  
│ [Text]    │                        [Button]   │  -> top most  
├───────────┼───────────────────────────────────┤  
│ [Button]  │  [Scrollable Container]           │  
│ [Button]  │                                   │  -> terminal windows size - header - footer  
│ [Button]  │  [Text] [InputText] [Button]      │  
├───────────┴───────────────────────────────────┤  
│        [Button] [Button]                      │  -> bottom most
└───────────────────────────────────────────────┘  

### Principle
**Critical Problem**
- scrolling on terminal is make the UI scrolled down
- styling, like: 
   - the window backgound, text color
   - text: size, color, style(bold,italic,regular)
   - widget (button, panel) background and text color, border, border size, border-color
+ The issue is that the horizontal container layout uses equal distribution (width_per_container = available_width // 
  len(self.containers)). But looking at the example.py structure:
  - Sidebar should be narrow (maybe 15-20 chars wide)
  - Main body should take the remaining width
The current logic gives equal width to both, but with gaps, this results in very narrow areas. 
  
**must do**
- always use configuration for styling
- coding layout must be simple, just define the widget value, its id/ref and where its nest to
- group same purpose code in one directory ( button.py, inputtext.py -> widget )

**void/musnt do**  
- under any condition NEVER NEVER NEVER execute example.py or anything with screen buffer thing, it will break terminal function where claude code is running, and i dont want to start new session because of it
- avoid making example_*.py
- never use hardcoded positioning or theming
- never add too much comment
- never execute example.py or any code containing with terminal screen buffer (ask me to execute it)
- avoid making version of code, always improve existing and do recreate if necessary

### Core Widget System
All widgets inherit from abstract `Widget` base class:
- **Widget**: Abstract base with position, visibility, focus management
- **Panel**: Container widget with borders and background colors  
- **Button**: Interactive button with click handlers and styling states
- **TextInput**: Text input field with cursor support and placeholder text

Widgets support CSS-like styling through `StyledWidget` mixin and configuration system.

### Layout Systems

#### Configuration-Driven Styling (`config/loader.py`, `styles.py`)
- YAML/JSON theme files in `themes/` directory
- Widget-specific styling: `widgets.Panel.bg_color`
- CSS-like selectors: `.primary`, `#submit-btn`  
- Pure ANSI color codes with intelligent fallbacks

### Terminal Management
- **Unified System**: Single terminal manager using copied Rich/Textual mechanisms
- **Alternate Screen**: Reliable `\x1b[?1049h` entry with proper restoration
- **Input Handling**: Raw terminal mode with complete key sequence parsing
- **Size Detection**: Dynamic terminal size updates with resize handling
- **Clean Exit**: Guaranteed cursor restoration and screen cleanup

## Key Design Patterns

### Widget Rendering Pipeline
1. App calls `layout.calculate_layout()` to position widgets
2. App calls `live_display.render_frame()` with widget list
3. Each widget's `render()` method returns styled ANSI strings
4. Live display system writes to screen with cursor positioning
5. Terminal control maintains alternate screen buffer state

### Configuration Cascade
1. Theme defaults (`theme.colors.primary`)
2. Widget type styles (`widgets.Button.bg_color`)  
3. CSS class styles (`.primary`)
4. CSS ID styles (`#submit-btn`)

### Zero-Dependency Strategy
- **ANSI Control Codes**: Direct escape sequence generation from copied Rich logic
- **Key Parsing**: Complete Textual key sequence mapping for cross-terminal compatibility
- **Color Handling**: RGB to ANSI conversion with 16-color fallbacks
- **Live Updates**: Threading-based refresh system without external dependencies
- **Screen Management**: Proper alternate screen handling with guaranteed cleanup

## File Structure

### Core Library (`retroshell/`)
- `config/loader.py`: Configuration loading and widget styling
- `styles.py`: CSS-like styling system with ANSI colors
- `app.py`: Main RetroApp with zero-dependency terminal control
- `widgets/`: Core widget classes (Panel, Button, TextInput)
- `layout/`: positioning layout engine

### Examples and Configuration  
- `example.py`: Main demo with zero dependencies
- `themes/`: YAML theme configuration files
- `setup.py`: Package definition with NO external dependencies

## Development Guidelines

### Widget Development
- Inherit from `Widget` abstract base class
- Implement `render()` method returning list of ANSI-styled strings  
- Support focus management via `handle_key()` method
- Use `style` dictionary for color and appearance properties
- Set dimensions after widget creation to avoid parameter conflicts

### Styling Best Practices  
- Use configuration files for themes rather than hardcoded colors
- Support ANSI color codes ('44', '31', etc.) with RGB fallbacks
- Apply widget configuration in `add_widget()` via `config.apply_to_widget()`
- Use `color_system.py` for intelligent color conversion and terminal detection

### Terminal Handling (Zero-Dependency)
- Always use alternate screen mode: `terminal_control.enter_alt_screen()`
- Use `live_display.py` for non-blocking updates without scroll issues
- Handle terminal resize via `terminal_manager.detect_size_changes()`
- Ensure clean exit with `terminal_control.exit_alt_screen()` and cursor restoration
- Parse all input through `key_parser.py` for cross-platform compatibility

### Event Handler Configuration
**Widget Key Handlers**: Each widget implements `handle_key(key: str) -> bool`
- **TextInput**: Handles 'space', 'backspace', 'left', 'right', and printable characters
- **Button**: Handles 'enter' and 'space' for activation  
- **Panel**: Handles scroll keys ('up', 'down', 'pageup', 'pagedown', 'home', 'end')

**Global Key Handlers**: Configure app-wide key handling
- `RetroApp.on_key_press = handler_function` - runs before widget handlers
- `TerminalApp(layout_renderer, key_handler=handler)` - raw terminal input handler

**Key Format**: KeyParser converts raw input to standard key names:
- Space: `' '` → `'space'` | Enter: `'\r'` → `'enter'` | Backspace: `'\x7f'` → `'backspace'`  
- Arrows: `'\x1b[A'` → `'up'` | Ctrl+C: `'\x03'` → `'ctrl+c'` | Tab: `'\t'` → `'tab'`
- Mouse events: `'\x1b[M...'` → ignored (prevents accidental exits)

**Debug Event Handling**: `export RETROSHELL_DEBUG=1` → writes to `retroshell_debug.log`

### Implementation Strategy
**Phase 1**: Copy core mechanisms from Rich/Textual
- Extract ANSI sequences from `kledge/rich/control.py` → `terminal/terminal_control.py`
- Copy Live display logic from `kledge/rich/live.py` → `terminal/live_display.py`
- Port key sequences from `kledge/textual/_ansi_sequences.py` → `key_parser.py`

**Phase 2**: Remove dependencies
- Update `app.py` to use new terminal control modules
- Remove Rich imports from `__init__.py`
- Update `setup.py` to remove Rich dependency
- Delete legacy Rich-based files

**Phase 3**: Testing
- Terminal window must not scroll, UI displays in place (fixed positioning)
- Verify percentage-based layouts survive terminal resize
- Check focus navigation between interactive widgets  
- Validate theme switching and color configuration loading
- Test across different terminal emulators (xterm, iTerm, Windows Terminal)