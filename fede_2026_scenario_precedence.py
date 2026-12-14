"""Compatibility import for the relocated scenario_precedence module."""
import sys
from src.nasdaq_strategy_lab.fede.definitive_2026 import fede_2026_scenario_precedence as _implementation

sys.modules[__name__] = _implementation
