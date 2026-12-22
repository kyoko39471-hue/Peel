"""
Create the Base64 text for sample 1 and 3.

Run it using "python3 make_samples.py"
"""
import base64, zlib

payload = 'Write-Output "http://example.com/payload"'

# Sample 1: EncodedCommand = Base64 of UTF-16LE text
print("Sample 1:", base64.b64encode(payload.encode("utf-16-le")).decode())

# Sample 3: raw Deflate, then Base64
c = zlib.compressobj(9, zlib.DEFLATED, -15)
print("Sample 3:",
      base64.b64encode(c.compress(payload.encode()) + c.flush()).decode())