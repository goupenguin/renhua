"""renhua v0.7.0 — 开源成熟基底嫁接版中文自然表达技能、硬事实核对与十万字整书连续性账本（纯标准库）。"""

from .facts import diff_facts, extract_facts
from .ledger import audit_ledger, build_brief, init_ledger, log_chapter
from .signals import REGISTERS, scan_signals

__version__ = "0.7.0"
__all__ = [
    "__version__", "REGISTERS", "extract_facts", "diff_facts", "scan_signals",
    "init_ledger", "log_chapter", "build_brief", "audit_ledger",
]
