# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

RetroShell is a minimal, zero-dependency retro terminal UI library for Python that provides clean, Textual-like terminal interfaces. The library uses copied mechanisms from Rich and Textual for reliable terminal control without external dependencies.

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
### Principle
**Critical Problem**
- scrolling on terminal is make the UI scrolled down
- styling, like: 
   - the window backgound, text color
   - text: size, color, style(bold,italic,regular)
   - widget (button, panel) background and text color, border, border size, border-color

**must do**
- always use configuration for styling
- coding layout must be simple, just define the widget value, its id/ref and where its nest to

**void/musnt do**  
- making example_*.py
- hardcoded positioning or theming

### Self-Contained Terminal System

**Zero-Dependency Architecture** - All terminal control mechanisms are built-in:

1. **Terminal Control** (`terminal_control.py`)
   - Pure ANSI escape sequences copied from Rich's control.py
   - Alternate screen buffer management: `\x1b[?1049h` / `\x1b[?1049l`
   - Cursor positioning: `\x1b[{y+1};{x+1}H`
   - Screen clearing and cursor visibility control

2. **Live Display System** (`live_display.py`) 
   - Non-blocking rendering with threading (copied from Rich's Live)
   - Screen buffer management without scroll issues
   - Automatic refresh and update cycles

3. **Key Input Parser** (`key_parser.py`)
   - Complete ANSI key sequence mapping from Textual
   - Function keys, arrows, control combinations
   - Cross-platform terminal compatibility

4. **Color System** (`color_system.py`)
   - RGB to ANSI color conversion
   - Terminal capability detection
   - Fallback to 16-color ANSI when needed


### Core Widget System
All widgets inherit from abstract `Widget` base class:
- **Widget**: Abstract base with position, visibility, focus management
- **Panel**: Container widget with borders and background colors  
- **Button**: Interactive button with click handlers and styling states
- **TextInput**: Text input field with cursor support and placeholder text

Widgets support CSS-like styling through `StyledWidget` mixin and configuration system.

### Layout Systems

#### Flow Layout (`flow_layout.py`)
- Div-like automatic positioning system
- Widgets flow vertically or horizontally with configurable gaps
- Supports nested containers for complex layouts
- Percentage-based sizing: `width="100%"`, `height="50%"`

#### Configuration-Driven Styling (`config.py`, `styles.py`)
- YAML/JSON theme files in `themes/` directory
- Widget-specific styling: `widgets.Panel.bg_color`
- CSS-like selectors: `.primary`, `#submit-btn`  
- Pure ANSI color codes with intelligent fallbacks

### Terminal Management (`terminal_manager.py`)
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

**Terminal Control Layer** (Copied from Rich/Textual):
- `terminal_control.py`: Pure ANSI escape sequences and control codes
- `live_display.py`: Non-blocking rendering system with threading
- `key_parser.py`: Complete ANSI key sequence mapping
- `color_system.py`: RGB to ANSI color conversion
- `terminal_manager.py`: Unified terminal management

**Widget & Layout System**:
- `app.py`: Main RetroApp with zero-dependency terminal control
- `widgets.py`: Core widget classes (Panel, Button, TextInput)
- `layout.py`: Absolute positioning layout engine
- `flow_layout.py`: CSS-like flow layout with containers

**Configuration & Styling**:
- `config.py`: Configuration loading and widget styling
- `styles.py`: CSS-like styling system with ANSI colors

**Legacy Files** (Remove):
- ~~`rich_app.py`~~ - Replaced by updated `app.py`
- ~~`rich_terminal.py`~~ - Functionality moved to `terminal_manager.py`
- ~~`terminal.py`~~ - Replaced by `terminal_control.py`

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

### Implementation Strategy
**Phase 1**: Copy core mechanisms from Rich/Textual
- Extract ANSI sequences from `rich/control.py` → `terminal_control.py`
- Copy Live display logic from `rich/live.py` → `live_display.py`
- Port key sequences from `textual/_ansi_sequences.py` → `key_parser.py`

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