#!/usr/bin/env python3
"""The old name of places3d.py, kept until 31 December 2027. Use tools/places3d.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from places3d import main  # noqa: E402

if __name__ == "__main__":
    print("place3d.py is now called places3d.py. This name goes away after 31 December 2027.", file=sys.stderr)
    sys.exit(main())
