"""renhua v0.9.0 — 全场景五模式中文自然表达技能、本机真迹库、写改分离、硬事实核对与十万字整书账本（纯标准库）。"""

from .facts import diff_facts, extract_facts, learn_edits
from .ledger import DEFAULT_VAULT, audit_ledger, build_brief, init_ledger, log_chapter, vault_add, vault_pick, vault_stats
from .signals import REGISTERS, scan_signals

__version__ = "0.9.0"
__all__ = ["__version__", "REGISTERS", "DEFAULT_VAULT", "extract_facts", "diff_facts", "learn_edits", "scan_signals", "init_ledger", "log_chapter", "build_brief", "audit_ledger", "vault_add", "vault_pick", "vault_stats"]
