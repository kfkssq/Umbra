"""Save material graphs in the actual editor renderer, then exercise their saved defaults."""
import unreal as u
from pathlib import Path
scripts=Path(u.Paths.project_dir()).resolve()/'Scripts'
exec(compile((scripts/'finalize_survival_polish.py').read_text(encoding='utf8'),'finalize_survival_polish.py','exec'))
exec(compile((scripts/'visual_survival_polish.py').read_text(encoding='utf8'),'visual_survival_polish.py','exec'))
