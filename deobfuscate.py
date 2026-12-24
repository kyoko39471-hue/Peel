"""
Read a script, peel off its layers one at a time in a loop, print the
result and the defanged URLs and IPs.
"""
import sys
from decoders import DECODERS
from iocs import find_urls, find_ips, defang



