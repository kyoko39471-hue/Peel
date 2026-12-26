"""
Read a script, peel off its layers one at a time in a loop, print the
result and the defanged URLs and IPs.
"""
import sys
from decoders import DECODERS
from iocs import find_urls, find_ips, defang

def read_sample(path: str) -> str:
    """
    Read a file and return its contents without leading or trailing whitespace.

    :param path: a string representing the path to a file
    :postcondition: open the file, strip spaces and newlines from both ends
    :return: the content of the file as a string
    """
    with open(path, encoding="utf-8") as file:
        content = file.read().strip()
        return content


def peel(text: str, max_passes=20) -> tuple[str, list[str]]:
    """
    Peel one layer per loop until nothing changes.

    :param text: a string
    :param max_passes: an int representing the max times of peel
    :precondition: text is a PowerShell script or command, as a string
    :return: a tuple containing the final text as str and layer names as list
    >>> peel('I`E`X ("hi")')
    ('hi', ['Backticks', 'IEX wrapper'])
    >>> peel('I`E`X ("hi")', max_passes=1)
    ('IEX ("hi")', ['Backticks'])
    """



def print_report(result, layers, urls, ips):
    pass


def main():
    pass


if __name__ == "__main__":
    main()