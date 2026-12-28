"""
Decode PowerShell obfuscation tricks, one layer at a time.
"""

import re, base64, binascii, zlib


def decode_encoded_command(text: str) -> tuple[str, list[str]]:
    """
    Find `-e`, `-ec`, `-enc` or `-EncodedCommand` followed by Base64 and decode it.

    The decoded command replaces the whole text, because `powershell -enc`
    is only the machinery that runs it.

    :param text: a string
    :precondition: text must be a string
    :postcondition: find a flag starting with -e (any case) followed by at
                    least 16 Base64 characters
    :postcondition: decode the Base64 into bytes, then the bytes into text
    :return: a tuple of the decoded text and ['EncodedCommand'] plus any extra
             layers, or (text, []) if no readable command was found

    >>> decode_encoded_command("powershell -enc SQBFAFgAIAAnAGgAaQAnAA==")
    ("IEX 'hi'", ['EncodedCommand'])
    >>> decode_encoded_command("Write-Output hi")
    ('Write-Output hi', [])
    >>> decode_encoded_command("powershell -ExecutionPolicy Bypass")
    ('powershell -ExecutionPolicy Bypass', [])
    """
    match = re.search(r"-e\w*\s+([A-Za-z0-9+/=]{16,})", text, re.IGNORECASE)
    if match is None:
        return text, []

    data = b64_to_bytes(match.group(1))
    if data is None:
        return text, []

    decoded = bytes_to_text(data)

    if decoded is None:
        return text, []

    new_text, extra_layers = decoded
    return new_text, ["EncodedCommand"] + extra_layers


def b64_to_bytes(s: str) -> bytes | None:
    """
    Reverse Base64 text into original bytes.

    :param s: a string
    :precondition: s must be a Base64 text as a string
    :postcondition: decode a Base64 string to bytes
    :return: original bytes or None if it is not a valide Base64

    >>> b64_to_bytes("aGVsbG8=")
    b'hello'
    >>> print(b64_to_bytes("Write-Output"))
    None
    """
    try:
        return base64.b64decode(s, validate=True)
    except binascii.Error:
        return None


def bytes_to_text(data: bytes) -> tuple[str, list[str]] | None:
    """
    Turn the bytes from a Base64 decode into readable text.

    Try UTF-16LE first, then UTF-8, then decompress the bytes and try again.

    :param data: bytes
    :precondition: data must be bytes
    :postcondition: decode data as UTF-16LE if every second byte is zero
    :postcondition: otherwise decode data as UTF-8
    :postcondition: otherwise decompress data with try_decompress, then decode
                    the result as UTF-8
    :postcondition: accept a result only if is_readable returns True
    :return: a tuple of the text and the extra layers ([], ['Deflate'] or
             ['Gzip']), or None if no readable text was found

    >>> bytes_to_text("hi".encode("utf-16-le"))
    ('hi', [])
    >>> import gzip
    >>> bytes_to_text(gzip.compress(b"hi"))
    ('hi', ['Gzip'])
    >>> print(bytes_to_text(bytes([255, 254, 0])))
    None
    """
    # 1. UTF-16LE: every second byte is zero, as in -EncodedCommand
    if set(data[1::2]) == {0}:
        try:
            text = data.decode("utf-16-le")
            if is_readable(text):
                return text, []
        except UnicodeDecodeError:
            pass

    # 2. UTF-8: plain text
    try:
        text = data.decode("utf-8")
        if is_readable(text):
            return text, []
    except UnicodeDecodeError:
        pass

    # 3. Compressed: decompress first, then decode as UTF-8
    result = try_decompress(data)
    if result is not None:
        unpacked, layer_name = result
        try:
            text = unpacked.decode("utf-8")
            if is_readable(text):
                return text, [layer_name]
        except UnicodeDecodeError:
            pass

    return None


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


def try_decompress(data: bytes) -> tuple[bytes, str] | None:
    """
    Decompress raw Deflate or Gzip data, or return None if neither works.

    :param data: raw bytes
    :precondition: data must be bytes
    :postcondition: decompress raw Deflate or Gzip data
    :return: either a tuple of (bytes, str), or None

    >>> import gzip
    >>> try_decompress(gzip.compress(b"hi"))
    (b'hi', 'Gzip')
    >>> print(try_decompress(b"hello"))
    None
    """
    try:
        return zlib.decompress(data, -15), "Deflate"
    except zlib.error:
        pass
    try:
        return zlib.decompress(data, 47), "Gzip"
    except zlib.error:
        return None


def decode_base64_string(text: str) -> tuple[str, list[str]]:
    """
    Find `FromBase64String('...')` and decode it.

    The decoded text replaces the whole text, because the code around
    FromBase64String is only the machinery that decodes and runs it.

    :param text: a string
    :precondition: text must be a string
    :postcondition: find FromBase64String (any case) with Base64 inside
                    single or double quotes
    :postcondition: decode the Base64 into bytes, then the bytes into text
    :return: a tuple of the decoded text and ['Base64'] plus any extra layers,
             or (text, []) if no readable text was found

    >>> decode_base64_string("[Convert]::FromBase64String('aGVsbG8gd29ybGQ=')")
    ('hello world', ['Base64'])
    >>> decode_base64_string("FromBase64String('Cy/KLEnV9S8tKSgtUcjIBAA=')")
    ('Write-Output hi', ['Base64', 'Deflate'])
    >>> decode_base64_string("Write-Output hi")
    ('Write-Output hi', [])
    """
    match = re.search(
        r"FromBase64String\(\s*['\"]([A-Za-z0-9+/=]+)['\"]\s*\)",
        text, re.IGNORECASE)
    if match is None:
        return text, []

    data = b64_to_bytes(match.group(1))
    if data is None:
        return text, []

    decoded = bytes_to_text(data)
    if decoded is None:
        return text, []

    new_text, extra_layers = decoded
    return new_text, ["Base64"] + extra_layers


def remove_backticks(text: str) -> tuple:
    """
    Remove backticks hidden inside words.

    :param text: a string
    :precondition: text must be a string
    :postcondition: remove every backtick that is not followed by a special
                    lowercase letter ("0abefnrtuv")
    :return: tuple containing a new cleaned string and layer name

    >>> remove_backticks("I`E`X")
    ('IEX', ['Backticks'])
    >>> remove_backticks("hello")
    ('hello', [])
    """

    # `(?!...)` means "not followed by"; regular expression (or regex)
    new_text = re.sub(pattern=r"`(?![0abefnrtuv])", repl="", string=text)
    if new_text == text:
        return text, []
    return new_text, ['Backticks']


def decode_char_codes(text: str) -> tuple[str, list[str]]:
    """
    Replace each `[char]NUMBER` with its character in double quotes.

    :param text: a string
    :precondition: text must be a string
    :postcondition: replace each `[char]NUMBER` with its character
    :return: tuple containing new text and layer name

    >>> decode_char_codes("[char]72 + [CHAR]0x69")
    ('"H" + "i"', ['Char codes'])
    """

    def quote_char_code(match: re.Match[str]) -> str:
        """Turn one [char]NUMBER match into its character in double quotes."""
        return '"' + char_code_to_str(match.group(1)) + '"'

    new_text = re.sub(
        pattern=r"\[char\]\s*(0x[0-9a-f]+|\d+)",
        repl=quote_char_code,
        string=text,
        flags=re.IGNORECASE
    )

    if new_text == text:
        return text, []
    return new_text, ['Char codes']


def char_code_to_str(code: str) -> str:
    """
    Turn one PowerShell char code into its character.

    :param code: a string
    :precondition: code must be a string representing a Unicode code point
    :postcondition: determine code is written in hex or decimal
    :postcondition: convert code to its character
    :return: a string with only one character

    >>> char_code_to_str("101")
    'e'
    >>> char_code_to_str("0x2E")
    '.'
    >>> char_code_to_str("0X2E")
    '.'
    """
    if code.lower().startswith("0x"):
        return chr(int(code, 16))
    return chr(int(code))


def join_split_strings(text: str) -> tuple[str, list[str]]:
    """
    Join quoted pieces glued together with `+`.

    :param text: a string
    :precondition: text must be a string
    :postcondition: join quoted pieces glued together with '+'
    :return: a tuple containing joined text and ['Split strings']

    >>> join_split_strings('"ht" + "tp" + "://"')
    ('"http://"', ['Split strings'])
    >>> join_split_strings("'a' + 'b'")
    ("'ab'", ['Split strings'])
    """
    new_text = text
    while True:
        joined = re.sub(
            pattern=r'"([^"]*)"\s*\+\s*"([^"]*)"',
            repl=r'"\1\2"',
            string=new_text
        )
        if joined == new_text:
            break
        new_text = joined
    while True:
        joined = re.sub(
            pattern=r"'([^']*)'\s*\+\s*'([^']*)'",
            repl=r"'\1\2'",
            string=new_text
        )
        if joined == new_text:
            break
        new_text = joined
    if new_text == text:
        return text, []
    return new_text, ['Split strings']


def unwrap_iex(text: str) -> tuple[str, list[str]]:
    """
    Return the inside of text if the whole text is IEX or Invoke-Expression.

    :param text: a string
    :precondition: text must be a string
    :postcondition: return the inside of text without IEX or Invoke-Expression
    :return: a tuple containing cleaned text and ['IEX wrapper']

    >>> unwrap_iex('IEX ("Write-Output 1")')
    ('Write-Output 1', ['IEX wrapper'])
    >>> unwrap_iex('Write-Output 1')
    ('Write-Output 1', [])
    """

    iex_match = re.fullmatch(
        r"\s*(?:iex|invoke-expression)\s*\(?\s*([\"'])(.*)\1\s*\)?\s*",
        text, re.IGNORECASE | re.DOTALL)
    if iex_match is None:
        return text, []
    return iex_match.group(2), ["IEX wrapper"]


DECODERS = [
    decode_encoded_command,
    decode_base64_string,
    remove_backticks,
    decode_char_codes,
    join_split_strings,
    unwrap_iex,
]