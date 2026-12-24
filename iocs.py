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


def find_ips(text: str) -> list[str]:
    """
    Find all the IP addresses in text.

    :param text: a string
    :return: a list of strings representing each IP address

    >>> find_ips("connect to 192.0.2.10 now")
    ['192.0.2.10']
    >>> find_ips("Write-Output 'http://192.0.2.10/payload'")
    ['192.0.2.10']
    """
    return re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", text)


def defang(text: str) -> str:
    """
    Defang(modify) a URL or IP address.

    :param text: a string
    :return: str, with `http` → `hxxp` at the start and every `.` → `[.]`

    >>> defang("http://example.com/a")
    'hxxp://example[.]com/a'
    >>> defang("192.0.2.10")
    '192[.]0[.]2[.]10'
    """
    if text.startswith("http"):
        text = "hxxp" + text[4:]
    return text.replace(".", "[.]")