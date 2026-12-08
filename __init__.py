"""
AI Author: plan and write comic novels with local language models.

Entry point: the `ai-author` command (AI_Author.cli).
"""

import sys

# Windows: a pyarrow whose DLLs fail to load makes `import transformers` crash with WinError 6714
# unless pyarrow is imported (or disabled) first. Done once here so every entry point is covered.
if sys.platform == "win32" and "pyarrow" not in sys.modules:
    try:
        import pyarrow  # noqa: F401
    except (OSError, ImportError):
        sys.modules["pyarrow"] = None
