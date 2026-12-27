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
    layers = []
    seen = {text}
    analyzed_text = text
    for _ in range(max_passes):
        new_text = analyzed_text
        new_layers = []
        for decoder in DECODERS:
            new_text, new_layers = decoder(analyzed_text)
            if new_layers:
                break
        if not new_layers or new_text in seen:
            break
        analyzed_text = new_text
        seen.add(analyzed_text)
        layers.extend(new_layers)
    return analyzed_text, layers


def print_report(result: str, layers: list, urls: list, ips: list) -> None:
    """
    Print the results of peeling.

    :param result: a string representing the decoded text
    :param layers: list of strings representing the peeled layers
    :param urls: list of strings representing the defanged urls
    :param ips: list of strings representing the defanged IP addresses
    :return: None, it prints
    """
    # start=1 so the report numbers layers the way people count ...
    # first Layer 1, not Layer 0, just for human eye.
    for i, name in enumerate(layers, start=1):
        print(f'Layer {i}: {name}')
    print(f"Result:  {result}")
    # .join() method combines elements of an iterable (like a list or tuple)
    # into a single string
    if urls:
        print(f"URLs:    {', '.join(urls)}")
    if ips:
        print(f"IPs:     {', '.join(ips)}")


def main():
    """
    Run the program.
    """
    # Check if the user ran the program correctly.
    # A good example: `python3 deobfuscate.py samples/sample2.ps1`
    if len(sys.argv) != 2:
        print("Usage: python3 deobfuscate.py <file>")
        return
    text = read_sample(sys.argv[1])
    analyzed_text, layers = peel(text)
    url_list = [defang(url) for url in find_urls(analyzed_text)]
    ip_list = [defang(ip) for ip in find_ips(analyzed_text)]
    print_report(analyzed_text, layers, url_list, ip_list)


if __name__ == "__main__":
    main()