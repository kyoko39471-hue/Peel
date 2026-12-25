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


def peel(text, max_passes=20):
    pass


def print_report(result, layers, urls, ips):
    pass


def main():
    pass


if __name__ == "__main__":
    main()