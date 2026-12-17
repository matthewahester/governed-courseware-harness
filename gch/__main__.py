"""`python -m gch ...` runs the gch command (gch/cli.py), for a checkout where `pip install -e .` was not run."""
import sys

from gch.cli import main

sys.exit(main())
