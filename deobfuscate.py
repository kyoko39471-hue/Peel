"""
Read a script, peel off its layers one at a time in a loop, print the
result and the defanged URLs and IPs.
"""

def is_readable(text: str) -> bool:
    """
    Determine if `text` isn't empty and at least 90% of its characters are printable.

    Make sure 90% or more characters are NOT control characters.

    90% is a tolerance: forgiving enough for real text,
    strict enough to reject wrongly decoded data.

    :param text: a string
    :return: a boolean

    >>> is_readable("hello")
    True
    >>> is_readable(chr(0) * 3 + "a")
    False
    >>> is_readable("")
    False
    """
    if not text:
        return False
    printable = 0
    for c in text:
        if c.isprintable() or c in "\r\n\t":
            printable += 1
    return printable / len(text) >= 0.9


