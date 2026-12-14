"""Compatibility import for the relocated ifvg module."""
import sys
from src.nasdaq_strategy_lab.fede.definitive_2026 import fede_2026_ifvg as _implementation

sys.modules[__name__] = _implementation
