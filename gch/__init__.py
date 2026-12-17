"""gch: one command, `gch`, for the harness's command surfaces (CURR-HARNESS-V1-FINAL-POLISH-001).

The harness runs from its checkout. This package only forwards: `gch <subcommand> ...` runs the matching script in
the checkout's scripts/ folder and exits with its exit code. gch/cli.py says how. Nothing under scripts/ imports
this package.
"""
__version__ = "1.0.0"   # kept equal to pyproject.toml and CITATION.cff (scripts/check_gch_cli.py checks it)
