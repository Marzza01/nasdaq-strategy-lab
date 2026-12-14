"""Compatibility import for the relocated historical fede_2025_bootcamp_bias_guard module."""
import sys
from src.nasdaq_strategy_lab.fede.historical import fede_2025_bootcamp_bias_guard as _implementation

sys.modules[__name__] = _implementation
