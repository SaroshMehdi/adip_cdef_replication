"""CDEF: underwater image enhancement by colour discrimination and exposure fusion.

See README.md for the settings and NOTES.md for the reasoning behind each stage.
"""
from .pipeline import enhance, load_config

__all__ = ["enhance", "load_config"]
