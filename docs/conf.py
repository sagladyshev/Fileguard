"""Настройки Sphinx."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
project = "FileGuard"
language = "ru"
extensions = ["sphinx.ext.autodoc", "sphinx.ext.napoleon"]
