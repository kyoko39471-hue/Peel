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

