"""
Decode PowerShell obfuscation tricks, one layer at a time.
"""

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
    :return: tuple containing cleaned string and layered name

    >>> remove_backticks("I`E`X")
    ('IEX', ['Backticks'])
    >>> remove_backticks("hello")
    ('hello', [])
    """

