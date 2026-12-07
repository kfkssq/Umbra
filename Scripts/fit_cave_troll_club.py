"""Apply the reviewed grip; never restore the old guessed offset."""
import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).with_name('apply_cave_troll_grip.py')))
