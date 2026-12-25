"""
Read a script, peel off its layers one at a time in a loop, print the
result and the defanged URLs and IPs.
"""
import sys
from decoders import DECODERS
from iocs import find_urls, find_ips, defang

def read_sample(path: str) -> str:
    """
    Open file through path and return its content.

    :param path: a string representing the path to a file
    :postcondition: open the file, strip spaces and newlines from both ends
    :return: the content of the file as a string
    """
    with open(path, encoding="utf-8") as f:




if __name__ == "__main__":
    main()