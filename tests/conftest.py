import sys
from pathlib import Path

# Lets the tests run from a plain checkout too (without `pip install -e .`).
ML_DIR = Path(__file__).resolve().parents[2]
if str(ML_DIR) not in sys.path:
    sys.path.insert(0, str(ML_DIR))
