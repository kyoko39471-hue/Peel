"""
Read a script, peel off its layers one at a time in a loop, print the
result and the defanged URLs and IPs.
"""

def is_readable(text: str) -> bool:
    """
    Determine if `text` isn't empty and at least 90% of its characters are printable.

    :param text: a string
    :return: a boolean

    >>> is_readable("hello")
    True
    >>> is_readable(chr(0) * 3 + "a")
    False
    >>> is_readable("")
    False
    """