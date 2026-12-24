"""
Find the URLs and IP addresses in the decoded text and defang them.
"""
import re

def find_urls(text: str) -> list[str]:
    """
    Find all the URLs in text.

    :param text: a string
    :return: a list of strings

    >>> find_urls("go to http://example.com/a now")
    ['http://example.com/a']
    >>> find_urls("Write-Output 'http://example.com/payload'")
    ['http://example.com/payload']
    """
    return re.findall(r"https?://[^\s'\"]+", text)