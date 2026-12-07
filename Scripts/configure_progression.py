"""Compatibility entry point for the current entity-currency configuration."""
import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).with_name('import_tevy_gold.py')))
