"""
Key parsing with ANSI sequences copied from Textual's _ansi_sequences.py
Provides cross-platform key parsing without external dependencies.
"""
from typing import Dict, Tuple, Union, Optional, List
from enum import Enum


class Keys(str, Enum):
    """Key constants copied from Textual's Keys enum"""
    # Control keys
    ControlA = "ctrl+a"
    ControlB = "ctrl+b" 
    ControlC = "ctrl+c"
    ControlD = "ctrl+d"
    ControlE = "ctrl+e"
    ControlF = "ctrl+f"
    ControlG = "ctrl+g"
    ControlH = "ctrl+h"
    ControlI = "ctrl+i"
    ControlJ = "ctrl+j"
    ControlK = "ctrl+k"
    ControlL = "ctrl+l"
    ControlM = "ctrl+m"
    ControlN = "ctrl+n"
    ControlO = "ctrl+o"
    ControlP = "ctrl+p"
    ControlQ = "ctrl+q"
    ControlR = "ctrl+r"
    ControlS = "ctrl+s"
    ControlT = "ctrl+t"
    ControlU = "ctrl+u"
    ControlV = "ctrl+v"
    ControlW = "ctrl+w"
    ControlX = "ctrl+x"
    ControlY = "ctrl+y"
    ControlZ = "ctrl+z"
    ControlAt = "ctrl+@"
    ControlBackslash = "ctrl+\\"
    ControlSquareClose = "ctrl+]"
    ControlCircumflex = "ctrl+^"
    ControlUnderscore = "ctrl+_"
    
    # Navigation
    Up = "up"
    Down = "down" 
    Left = "left"
    Right = "right"
    Home = "home"
    End = "end"
    PageUp = "pageup"
    PageDown = "pagedown"
    Insert = "insert"
    Delete = "delete"
    
    # Special keys
    Escape = "escape"
    Enter = "enter"
    Space = "space"
    Tab = "tab"
    BackTab = "shift+tab"
    Backspace = "backspace"
    
    # Function keys
    F1 = "f1"
    F2 = "f2"
    F3 = "f3"
    F4 = "f4"
    F5 = "f5"
    F6 = "f6"
    F7 = "f7"
    F8 = "f8"
    F9 = "f9"
    F10 = "f10"
    F11 = "f11"
    F12 = "f12"
    
    # Shift combinations
    ShiftUp = "shift+up"
    ShiftDown = "shift+down"
    ShiftLeft = "shift+left"
    ShiftRight = "shift+right"
    ShiftHome = "shift+home"
    ShiftEnd = "shift+end"
    ShiftDelete = "shift+delete"
    ShiftPageUp = "shift+pageup"
    ShiftPageDown = "shift+pagedown"
    
    # Control combinations
    ControlUp = "ctrl+up"
    ControlDown = "ctrl+down"
    ControlLeft = "ctrl+left"
    ControlRight = "ctrl+right"
    ControlHome = "ctrl+home"
    ControlEnd = "ctrl+end"
    ControlDelete = "ctrl+delete"
    ControlPageUp = "ctrl+pageup"
    ControlPageDown = "ctrl+pagedown"


class IgnoredSequence:
    """Marker for sequences that should be ignored"""
    pass


IGNORE_SEQUENCE = IgnoredSequence()

# ANSI sequence to key mapping copied from Textual's ANSI_SEQUENCES_KEYS
ANSI_SEQUENCES_KEYS: Dict[str, Union[Tuple[Keys, ...], str, IgnoredSequence]] = {
    # Control keys
    " ": (Keys.Space,),
    "\r": (Keys.Enter,),
    "\x00": (Keys.ControlAt,),
    "\x01": (Keys.ControlA,),
    "\x02": (Keys.ControlB,),
    "\x03": (Keys.ControlC,),
    "\x04": (Keys.ControlD,),
    "\x05": (Keys.ControlE,),
    "\x06": (Keys.ControlF,),
    "\x07": (Keys.ControlG,),
    "\x08": (Keys.Backspace,),
    "\x09": (Keys.Tab,),
    "\x0a": (Keys.ControlJ,),
    "\x0b": (Keys.ControlK,),
    "\x0c": (Keys.ControlL,),
    "\x0e": (Keys.ControlN,),
    "\x0f": (Keys.ControlO,),
    "\x10": (Keys.ControlP,),
    "\x11": (Keys.ControlQ,),
    "\x12": (Keys.ControlR,),
    "\x13": (Keys.ControlS,),
    "\x14": (Keys.ControlT,),
    "\x15": (Keys.ControlU,),
    "\x16": (Keys.ControlV,),
    "\x17": (Keys.ControlW,),
    "\x18": (Keys.ControlX,),
    "\x19": (Keys.ControlY,),
    "\x1a": (Keys.ControlZ,),
    "\x1b": (Keys.Escape,),
    "\x1b\x1b": (Keys.Escape,),  # Windows double escape
    "\x1c": (Keys.ControlBackslash,),
    "\x1d": (Keys.ControlSquareClose,),
    "\x1e": (Keys.ControlCircumflex,),
    "\x1f": (Keys.ControlUnderscore,),
    "\x7f": (Keys.Backspace,),
    "\x1b\x7f": (Keys.ControlW,),
    
    # Navigation keys
    "\x1b[1~": (Keys.Home,),  # tmux
    "\x1b[2~": (Keys.Insert,),
    "\x1b[3~": (Keys.Delete,),
    "\x1b[4~": (Keys.End,),  # tmux
    "\x1b[5~": (Keys.PageUp,),
    "\x1b[6~": (Keys.PageDown,),
    "\x1b[7~": (Keys.Home,),  # xrvt
    "\x1b[8~": (Keys.End,),  # xrvt
    "\x1b[Z": (Keys.BackTab,),  # shift + tab
    "\x1b\x09": (Keys.BackTab,),  # Linux console
    "\x1b[~": (Keys.BackTab,),  # Windows console
    
    # Function keys
    "\x1bOP": (Keys.F1,),
    "\x1bOQ": (Keys.F2,),
    "\x1bOR": (Keys.F3,),
    "\x1bOS": (Keys.F4,),
    "\x1b[[A": (Keys.F1,),  # Linux console
    "\x1b[[B": (Keys.F2,),  # Linux console
    "\x1b[[C": (Keys.F3,),  # Linux console
    "\x1b[[D": (Keys.F4,),  # Linux console
    "\x1b[[E": (Keys.F5,),  # Linux console
    "\x1b[11~": (Keys.F1,),  # rxvt-unicode
    "\x1b[12~": (Keys.F2,),  # rxvt-unicode
    "\x1b[13~": (Keys.F3,),  # rxvt-unicode
    "\x1b[14~": (Keys.F4,),  # rxvt-unicode
    "\x1b[15~": (Keys.F5,),
    "\x1b[17~": (Keys.F6,),
    "\x1b[18~": (Keys.F7,),
    "\x1b[19~": (Keys.F8,),
    "\x1b[20~": (Keys.F9,),
    "\x1b[21~": (Keys.F10,),
    "\x1b[23~": (Keys.F11,),
    "\x1b[24~": (Keys.F12,),
    
    # Arrow keys (Normal cursor mode)
    "\x1b[A": (Keys.Up,),
    "\x1b[B": (Keys.Down,),
    "\x1b[C": (Keys.Right,),
    "\x1b[D": (Keys.Left,),
    "\x1b[H": (Keys.Home,),
    "\x1b[F": (Keys.End,),
    
    # Arrow keys (Application cursor mode)
    "\x1bOA": (Keys.Up,),
    "\x1bOB": (Keys.Down,),
    "\x1bOC": (Keys.Right,),
    "\x1bOD": (Keys.Left,),
    "\x1bOF": (Keys.End,),
    "\x1bOH": (Keys.Home,),
    
    # Shift + arrows
    "\x1b[1;2A": (Keys.ShiftUp,),
    "\x1b[1;2B": (Keys.ShiftDown,),
    "\x1b[1;2C": (Keys.ShiftRight,),
    "\x1b[1;2D": (Keys.ShiftLeft,),
    "\x1b[1;2F": (Keys.ShiftEnd,),
    "\x1b[1;2H": (Keys.ShiftHome,),
    
    # Control + arrows
    "\x1b[1;5A": (Keys.ControlUp,),
    "\x1b[1;5B": (Keys.ControlDown,),
    "\x1b[1;5C": (Keys.ControlRight,),
    "\x1b[1;5D": (Keys.ControlLeft,),
    "\x1b[1;5F": (Keys.ControlEnd,),
    "\x1b[1;5H": (Keys.ControlHome,),
    
    # Control + other keys  
    "\x1b[3;5~": (Keys.ControlDelete,),
    "\x1b[5;5~": (Keys.ControlPageUp,),
    "\x1b[6;5~": (Keys.ControlPageDown,),
    
    # Shift + other keys
    "\x1b[3;2~": (Keys.ShiftDelete,),
    "\x1b[5;2~": (Keys.ShiftPageUp,),
    "\x1b[6;2~": (Keys.ShiftPageDown,),
    
    # Scroll events (tmux style)
    "\x1b[62~": "scroll_up",
    "\x1b[63~": "scroll_down", 
    
    # Mouse events - should be ignored to prevent exit triggers
    # Mouse reports start with \x1b[M and are followed by 3 bytes
    # We'll handle these in a special way in the parser
    
    # Focus events
    "\x1b[I": IGNORE_SEQUENCE,  # Focus in
    "\x1b[O": IGNORE_SEQUENCE,  # Focus out
    
    # Ignored sequences (from Textual's ignore list)
    "\x1b[E": IGNORE_SEQUENCE,  # Numeric keypad 5 (not in number mode)
    "\x1b[G": IGNORE_SEQUENCE,  # Linux console
}


class KeyParser:
    """Parse ANSI key sequences into Key events"""
    
    def __init__(self):
        self.buffer = ""
        self.max_sequence_length = max(len(seq) for seq in ANSI_SEQUENCES_KEYS.keys())
    
    def feed(self, data: str) -> List[str]:
        """Feed data to parser and return list of parsed keys"""
        self.buffer += data
        keys = []
        
        while self.buffer:
            key = self._parse_next_key()
            if key is None:
                break
            if key != IGNORE_SEQUENCE:
                keys.append(key)
        
        return keys
    
    def _parse_next_key(self) -> Optional[Union[str, IgnoredSequence]]:
        """Parse next key from buffer"""
        if not self.buffer:
            return None
        
        # Debug logging
        try:
            from ..utils.debug import debug_log
            debug_log(f"Parsing buffer: {repr(self.buffer[:20])}")
        except:
            pass
        
        # Handle mouse events first (they have variable length)
        if self.buffer.startswith('\x1b[M') and len(self.buffer) >= 6:
            # Mouse report: ESC[M + 3 bytes (button, x, y)
            try:
                from ..utils.debug import debug_log
                mouse_data = self.buffer[:6]
                debug_log(f"Mouse event: {repr(mouse_data)}")
                
                # Parse mouse event: ESC[M + button + x + y
                button = ord(mouse_data[3]) - 32
                x = ord(mouse_data[4]) - 32
                y = ord(mouse_data[5]) - 32
                
                # Return mouse event data instead of ignoring
                self.buffer = self.buffer[6:]
                return f"mouse_{button}_{x}_{y}"
            except:
                pass
            self.buffer = self.buffer[6:]  # Skip the entire mouse report
            return IGNORE_SEQUENCE
        
        # Handle mouse wheel events (different format)
        if self.buffer.startswith('\x1b[<'):
            # SGR mouse format: ESC[<...m or ESC[<...M
            end_pos = -1
            for i, char in enumerate(self.buffer[3:], 3):
                if char in ['m', 'M']:
                    end_pos = i + 1
                    break
            if end_pos > 0:
                # Extract the full sequence to check if it's a scroll event
                sequence = self.buffer[:end_pos]
                try:
                    from ..utils.debug import debug_log
                    debug_log(f"Mouse wheel sequence: {repr(sequence)}")
                    
                    # Parse SGR mouse format directly from the sequence string
                    # Format: ESC[<button;x;yM or ESC[<button;x;ym
                    try:
                        # Extract the inner part between < and M/m
                        inner = sequence[3:-1]  # Remove ESC[< and M/m
                        parts = inner.split(';')
                        
                        if len(parts) >= 3:
                            button = int(parts[0])
                            x = int(parts[1])
                            y = int(parts[2])
                            press = sequence.endswith('M')
                            
                            debug_log(f"SGR mouse: button={button}, x={x}, y={y}, press={press}")
                            
                            # Check for wheel events - try different button codes
                            # Standard wheel codes: 64=up, 65=down, 66=left, 67=right
                            # Alternative codes: 4=up, 5=down (some terminals)
                            # macOS might use other codes
                            if button in [64, 4]:  # Wheel up
                                debug_log(f"Converting button {button} to scroll_up")
                                self.buffer = self.buffer[end_pos:]
                                return 'scroll_up'
                            elif button in [65, 5]:  # Wheel down
                                debug_log(f"Converting button {button} to scroll_down") 
                                self.buffer = self.buffer[end_pos:]
                                return 'scroll_down'
                            elif button == 66:  # Wheel left
                                debug_log("Converting mouse wheel left to scroll_left")
                                self.buffer = self.buffer[end_pos:]
                                return 'scroll_left'
                            elif button == 67:  # Wheel right
                                debug_log("Converting mouse wheel right to scroll_right")
                                self.buffer = self.buffer[end_pos:]
                                return 'scroll_right'
                            else:
                                # Regular click/motion event
                                if button >= 32:  # Motion events have button + 32
                                    event_type = "motion"
                                    actual_button = button - 32
                                    debug_log(f"Mouse {event_type}: button={actual_button} at ({x},{y})")
                                    self.buffer = self.buffer[end_pos:]
                                    return f"mouse_{event_type}_{actual_button}_{x}_{y}"
                                else:
                                    event_type = "press" if press else "release"
                                    debug_log(f"Mouse {event_type}: button={button} at ({x},{y})")
                                    self.buffer = self.buffer[end_pos:]
                                    return f"mouse_{event_type}_{button}_{x}_{y}"
                                    
                    except (ValueError, IndexError):
                        debug_log(f"Failed to parse SGR sequence: {sequence}")
                        pass
                except:
                    pass
                
                self.buffer = self.buffer[end_pos:]
                return IGNORE_SEQUENCE
        
        # Try to match ANSI sequences (longest first)
        for length in range(min(len(self.buffer), self.max_sequence_length), 0, -1):
            sequence = self.buffer[:length]
            if sequence in ANSI_SEQUENCES_KEYS:
                self.buffer = self.buffer[length:]
                result = ANSI_SEQUENCES_KEYS[sequence]
                
                if isinstance(result, IgnoredSequence):
                    return IGNORE_SEQUENCE
                elif isinstance(result, tuple):
                    return result[0].value  # Return first key in tuple
                else:
                    return result
        
        # No ANSI sequence matched, treat as regular character
        char = self.buffer[0]
        self.buffer = self.buffer[1:]
        
        # Filter out control characters that aren't printable
        if ord(char) < 32 and char not in ['\t', '\n', '\r']:
            return None
        
        return char
    
    def clear(self):
        """Clear the input buffer"""
        self.buffer = ""


def parse_key_sequence(sequence: str) -> Optional[str]:
    """Parse a single key sequence and return the key name"""
    parser = KeyParser()
    keys = parser.feed(sequence)
    return keys[0] if keys else None