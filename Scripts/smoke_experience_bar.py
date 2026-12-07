"""Validate the live XP strip and level badge after progression."""
from pathlib import Path
exec(compile((Path(__file__).with_name('smoke_progression_hud.py')).read_text(encoding='utf8'), 'smoke_progression_hud.py', 'exec'))
