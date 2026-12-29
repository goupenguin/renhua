"""renhua v0.3.0 — 极简中文事实核对与表面机器腔路标工具（纯标准库，零过拟合规则）。"""

from .facts import diff_facts, extract_facts
from .signals import REGISTERS, scan_signals

__version__ = "0.3.0"
__all__ = ["__version__", "REGISTERS", "extract_facts", "diff_facts", "scan_signals"]
