"""
Display utilities for text rendering and layout calculations
"""
import unicodedata


def get_char_width(char):
    """
    Get the display width of a single character.
    
    Returns:
    - 2 for emoji and wide characters (they take 2 visual columns)
    - 1 for normal characters  
    - 0 for combining characters
    """
    code_point = ord(char)
    
    # Emoji ranges (most common) - take 2 visual columns
    if (0x1F600 <= code_point <= 0x1F64F or  # Emoticons
        0x1F300 <= code_point <= 0x1F5FF or  # Symbols & Pictographs
        0x1F680 <= code_point <= 0x1F6FF or  # Transport & Map
        0x1F1E0 <= code_point <= 0x1F1FF or  # Regional indicators
        0x2600 <= code_point <= 0x26FF or   # Miscellaneous symbols
        0x2700 <= code_point <= 0x27BF):    # Dingbats
        return 2
    # East Asian wide characters
    elif unicodedata.east_asian_width(char) in ('F', 'W'):
        return 2
    # Combining characters don't add width
    elif unicodedata.combining(char):
        return 0
    else:
        return 1


def get_text_width(text):
    """
    Calculate the total display width of a text string.
    Accounts for emoji, wide characters, and combining characters.
    """
    width = 0
    for char in text:
        width += get_char_width(char)
    return width


def get_max_line_width(lines):
    """
    Get the maximum display width among multiple text lines.
    """
    if not lines:
        return 0
    return max(get_text_width(str(line)) for line in lines)