import sys
from pathlib import Path

# Import the pure-Python engine without importing Home Assistant.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components" / "outfit"))
