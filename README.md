# Peel

A Python tool that peels the obfuscation layers off a PowerShell script and shows the hidden command and its URLs
**without ever running the script**.

Attackers often hide the first stage of an attack in one scrambled line of PowerShell ([MITRE ATT&CK T1027](https://attack.mitre.org/techniques/T1027/)). Peel decodes it statically, one layer at a time.

## Example

```text
$ python3 deobfuscate.py samples/sample3.ps1
Layer 1: Base64
Layer 2: Deflate
Result:  Write-Output "http://example.com/payload"
URLs:    hxxp://example[.]com/payload
```

## What it decodes

- Base64 (`FromBase64String`) and `-EncodedCommand` (UTF-16LE)
- Deflate and Gzip compression
- Split strings: `"ht" + "tp"`
- Backticks: ``I`E`X``
- Char codes: `[char]101`, `[char]0x65`
- `IEX (...)` wrappers

URLs and IP addresses are defanged (`hxxp://example[.]com`) so nobody clicks them by accident.

## Usage

Python 3, standard library only. Run from the project folder:

```bash
python3 deobfuscate.py samples/sample1.ps1   # decode one script
python3 check.py                             # test all samples against their expected output
```

## Safety

- Peel only reads and transforms text. It never runs PowerShell, `eval` or `exec`.
- All samples are self-written and harmless: the payload is `Write-Output`, and the addresses use `example.com` and `192.0.2.x`, which are reserved for documentation.
