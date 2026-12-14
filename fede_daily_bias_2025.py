"""Compatibility import for the relocated historical fede_daily_bias_2025 module."""
import sys
from src.nasdaq_strategy_lab.fede.historical import fede_daily_bias_2025 as _implementation

sys.modules[__name__] = _implementation
