"""
Terminal control with ANSI escape sequences copied from Rich's control.py
Provides reliable terminal control without external dependencies.
"""
import sys
from typing import Dict, Callable, Any
from enum import IntEnum


class ControlType(IntEnum):
    """Control sequence types copied from Rich"""
    BELL = 1
    CARRIAGE_RETURN = 2
    HOME = 3
    CLEAR = 4
    ENABLE_ALT_SCREEN = 5
    DISABLE_ALT_SCREEN = 6
    SHOW_CURSOR = 7
    HIDE_CURSOR = 8
    CURSOR_UP = 9
    CURSOR_DOWN = 10
    CURSOR_FORWARD = 11
    CURSOR_BACKWARD = 12
    CURSOR_MOVE_TO_COLUMN = 13
    ERASE_IN_LINE = 14
    CURSOR_MOVE_TO = 15
    SET_WINDOW_TITLE = 16


# ANSI escape sequence mappings copied from Rich's CONTROL_CODES_FORMAT
CONTROL_SEQUENCES: Dict[int, Callable[..., str]] = {
    ControlType.BELL: lambda: "\x07",
    ControlType.CARRIAGE_RETURN: lambda: "\r",
    ControlType.HOME: lambda: "\x1b[H",
    ControlType.CLEAR: lambda: "\x1b[2J",
    ControlType.ENABLE_ALT_SCREEN: lambda: "\x1b[?1049h",
    ControlType.DISABLE_ALT_SCREEN: lambda: "\x1b[?1049l",
    ControlType.SHOW_CURSOR: lambda: "\x1b[?25h",
    ControlType.HIDE_CURSOR: lambda: "\x1b[?25l",
    ControlType.CURSOR_UP: lambda param: f"\x1b[{param}A",
    ControlType.CURSOR_DOWN: lambda param: f"\x1b[{param}B",
    ControlType.CURSOR_FORWARD: lambda param: f"\x1b[{param}C",
    ControlType.CURSOR_BACKWARD: lambda param: f"\x1b[{param}D",
    ControlType.CURSOR_MOVE_TO_COLUMN: lambda param: f"\x1b[{param+1}G",
    ControlType.ERASE_IN_LINE: lambda param: f"\x1b[{param}K",
    ControlType.CURSOR_MOVE_TO: lambda x, y: f"\x1b[{y+1};{x+1}H",
    ControlType.SET_WINDOW_TITLE: lambda title: f"\x1b]0;{title}\x07",
}


class TerminalControl:
    """Terminal control using pure ANSI escape sequences"""
    
    @staticmethod
    def write(sequence: str) -> None:
        """Write control sequence to stdout"""
        sys.stdout.write(sequence)
        sys.stdout.flush()
    
    @classmethod
    def bell(cls) -> str:
        """Ring the terminal bell"""
        return CONTROL_SEQUENCES[ControlType.BELL]()
    
    @classmethod
    def home(cls) -> str:
        """Move cursor to home position (0,0)"""
        return CONTROL_SEQUENCES[ControlType.HOME]()
    
    @classmethod
    def clear(cls) -> str:
        """Clear the entire screen"""
        return CONTROL_SEQUENCES[ControlType.CLEAR]()
    
    @classmethod
    def clear_and_home(cls) -> str:
        """Clear screen and move cursor to home"""
        return cls.clear() + cls.home()
    
    @classmethod
    def enter_alt_screen(cls) -> str:
        """Enter alternate screen buffer - prevents scrolling issues"""
        return CONTROL_SEQUENCES[ControlType.ENABLE_ALT_SCREEN]() + cls.home()
    
    @classmethod 
    def exit_alt_screen(cls) -> str:
        """Exit alternate screen buffer - restore original content"""
        return CONTROL_SEQUENCES[ControlType.DISABLE_ALT_SCREEN]()
    
    @classmethod
    def show_cursor(cls, show: bool = True) -> str:
        """Show or hide the cursor"""
        return CONTROL_SEQUENCES[
            ControlType.SHOW_CURSOR if show else ControlType.HIDE_CURSOR
        ]()
    
    @classmethod
    def hide_cursor(cls) -> str:
        """Hide the cursor"""
        return cls.show_cursor(False)
    
    @classmethod
    def move_to(cls, x: int, y: int) -> str:
        """Move cursor to absolute position (x, y)"""
        return CONTROL_SEQUENCES[ControlType.CURSOR_MOVE_TO](x, y)
    
    @classmethod
    def move_up(cls, lines: int = 1) -> str:
        """Move cursor up by specified lines"""
        return CONTROL_SEQUENCES[ControlType.CURSOR_UP](lines)
    
    @classmethod
    def move_down(cls, lines: int = 1) -> str:
        """Move cursor down by specified lines"""
        return CONTROL_SEQUENCES[ControlType.CURSOR_DOWN](lines)
    
    @classmethod
    def move_left(cls, cols: int = 1) -> str:
        """Move cursor left by specified columns"""
        return CONTROL_SEQUENCES[ControlType.CURSOR_BACKWARD](cols)
    
    @classmethod
    def move_right(cls, cols: int = 1) -> str:
        """Move cursor right by specified columns"""
        return CONTROL_SEQUENCES[ControlType.CURSOR_FORWARD](cols)
    
    @classmethod
    def move_to_column(cls, col: int) -> str:
        """Move cursor to specific column on current line"""
        return CONTROL_SEQUENCES[ControlType.CURSOR_MOVE_TO_COLUMN](col)
    
    @classmethod
    def erase_line(cls, mode: int = 0) -> str:
        """Erase current line. Mode: 0=to end, 1=to start, 2=entire line"""
        return CONTROL_SEQUENCES[ControlType.ERASE_IN_LINE](mode)
    
    @classmethod
    def set_title(cls, title: str) -> str:
        """Set terminal window title"""
        return CONTROL_SEQUENCES[ControlType.SET_WINDOW_TITLE](title)


# Convenience functions for direct terminal control
def enter_alt_screen() -> None:
    """Enter alternate screen mode - essential for preventing scroll issues"""
    TerminalControl.write(TerminalControl.enter_alt_screen())

def exit_alt_screen() -> None:
    """Exit alternate screen mode - restore original terminal content"""
    TerminalControl.write(TerminalControl.exit_alt_screen())

def clear_screen() -> None:
    """Clear the screen and move cursor to home"""
    TerminalControl.write(TerminalControl.clear_and_home())

def hide_cursor() -> None:
    """Hide the cursor"""
    TerminalControl.write(TerminalControl.hide_cursor())

def show_cursor() -> None:
    """Show the cursor"""
    TerminalControl.write(TerminalControl.show_cursor(True))

def move_to(x: int, y: int) -> None:
    """Move cursor to position (x, y)"""
    TerminalControl.write(TerminalControl.move_to(x, y))