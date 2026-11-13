"""Text helpers for the two languages the feature speaks (English source,
Spanish catalog in translations/)."""

from babel.lists import format_list
from splent_framework.managers.locale_manager import current_locale


def N_(message: str) -> str:
    """Mark a message for the catalog (pybabel reads N_). It is translated
    where it is shown, so the constant stays the English text."""
    return message


def or_list(items) -> str:
    """'@us.es or @alum.us.es' in the language of the page."""
    items = list(items)
    if not items:
        return ""
    try:
        return format_list(items, style="or", locale=current_locale())
    except Exception:  # an unknown locale: still readable
        return " / ".join(items)
