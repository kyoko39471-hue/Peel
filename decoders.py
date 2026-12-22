"""
Decode PowerShell obfuscation tricks, one layer at a time.
"""

import re

def char_code_to_str(code: str) -> str:
    """
    Turn one PowerShell char code into its character.

    :param code: a string
    :precondition: code must be a string representing a Unicode code point
    :postcondition: determine code is written in hex or decimal
    :postcondition: convert code to its character
    :return: a string with only one character

    >>> char_code_to_str("101")
    'e'
    >>> char_code_to_str("0x2E")
    '.'
    """
    if code.startswith("0x"):
        return chr(int(code, 16))
    return chr(int(code))


def remove_backticks(text) -> tuple:
    """
    Remove backticks hidden inside words.

    :param text: a string
    :precondition: text must be a string
    :postcondition: remove every backtick that is not followed by a special
                    lowercase letter ("0abefnrtuv")
    :return: tuple containing a new cleaned string and layer name

    >>> remove_backticks("I`E`X")
    ('IEX', ['Backticks'])
    >>> remove_backticks("hello")
    ('hello', [])
    """

    # `(?!...)` means "not followed by"; regular expression (or regex)
    new_text = re.sub(pattern=r"`(?![0abefnrtuv])", repl="", string=text)
    if new_text == text:
        return text, []
    return new_text, ['Backticks']


def decode_char_codes(text) -> tuple:
    """
    Replace each `[char]NUMBER` with its character in double quotes.

    :param text: a string
    :precondition: text must be a string
    :postcondition: replace each `[char]NUMBER` with its character
    :return: tuple containing new text and layer name

    >>> decode_char_codes("[char]72 + [CHAR]0x69")
    ('"H" + "i"', ['Char codes'])
    """
