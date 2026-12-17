"""Pure formatting helpers shared by SIGMA application modules."""
from html import escape

import pandas as pd


def angka(value, desimal=0):
    """Format numeric values using Indonesian decimal and thousands separators."""
    if pd.isna(value):
        return "—"
    return f"{value:,.{desimal}f}".translate(str.maketrans(".,", ",."))


def bersih(value):
    """Return a trimmed display value, using an em dash for empty values."""
    return "—" if pd.isna(value) or not str(value).strip() else str(value).strip()


def html(value):
    """Return an HTML-escaped display value."""
    return escape(bersih(value), quote=True)
