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
    result, _ = peel(read_sample(f"samples/sample{n}.ps1"))
    expected = read_sample(f"samples/sample{n}.expected.txt")

    if result == expected:
        print(f"Sample {n}: PASS")
        return True

    print(f"Sample {n}: FAIL")
    print(f"  expected: {expected}")
    print(f"  actual:   {result}")
    return False


def main():
    """
    Run the program.
    """
    results = [check_sample(n) for n in range(1, 5)]
    print(f"{sum(results)}/{len(results)} passed")


if __name__ == "__main__":
    main()
