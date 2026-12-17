"""Coordinates and geodesy without third-party dependencies.

Importing the package changes nothing: no logging configuration, no environment, no files (ADR 0004).
"""

from ergaleiothiki import atlas, crs, geodesy, kiklos, perdix, tididi

__all__ = ["atlas", "crs", "geodesy", "kiklos", "perdix", "tididi"]
