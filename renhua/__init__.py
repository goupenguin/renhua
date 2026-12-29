"""renhua v0.8.0 — 全场景五模式中文自然表达技能、硬事实核对、亲改对比学习与十万字整书账本（纯标准库）。"""

from .facts import diff_facts, extract_facts, learn_edits
from .ledger import audit_ledger, build_brief, init_ledger, log_chapter
from .signals import REGISTERS, scan_signals

__version__ = "0.8.0"
__all__ = ["__version__", "REGISTERS", "extract_facts", "diff_facts", "learn_edits", "scan_signals", "init_ledger", "log_chapter", "build_brief", "audit_ledger"]
