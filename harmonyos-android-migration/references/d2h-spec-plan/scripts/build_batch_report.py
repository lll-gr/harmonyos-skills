#!/usr/bin/env python3
"""Render the v2 execution view; never rewrite the execution ledger."""
import sys
from spec_runtime import main

if __name__ == '__main__':
    sys.argv.insert(1, 'render')
    raise SystemExit(main())
