import sys
from pathlib import Path
ART = Path(__file__).resolve().parents[2] / "artifact"
sys.path.insert(0, str(ART))
