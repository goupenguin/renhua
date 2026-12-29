"""renhua v0.5.0 — 极简中文事实核对、表面机器腔路标与十万字整书连续性账本（纯标准库）。"""

from .facts import diff_facts, extract_facts
from .ledger import audit_ledger, build_brief, init_ledger, log_chapter
from .signals import REGISTERS, scan_signals

__version__ = "0.5.0"
__all__ = [
    "__version__", "REGISTERS", "extract_facts", "diff_facts", "scan_signals",
    "init_ledger", "log_chapter", "build_brief", "audit_ledger",
]
