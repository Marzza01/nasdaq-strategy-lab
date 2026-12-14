"""Compatibility import for the relocated htf_alignment module."""
import sys
from src.nasdaq_strategy_lab.fede.definitive_2026 import fede_2026_htf_alignment as _implementation

sys.modules[__name__] = _implementation
