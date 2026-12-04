#!/usr/bin/env python3
"""A fake `gh` for the evals of the development skill (1.27): with `github: sin-acceso` in the scenario it answers
everything as a repository the account does not see («HTTP 404», and exits with 1), without network. run.py puts a
folder with this `gh` first in the conversation's PATH.
"""
import sys

print("gh: Not Found (HTTP 404)", file=sys.stderr)
sys.exit(1)
