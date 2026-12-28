"""
Run the security tool on samples 1-4 and compare each result with its
`.expected.text`.
"""

from deobfuscate import read_sample, peel

def check_sample(n: int) -> bool:
    """
    Determine if peel's result for samples/sampleN.ps1 equals expected.

    :param n: an integer representing the sample number
    :precondition: n is an integer from 1 to 4
    :return: True if the result matches expected, False otherwise
    """
