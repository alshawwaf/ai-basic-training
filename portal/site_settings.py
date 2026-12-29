"""The layout of the home page.

There are two layouts: `cards` (the stages with their lesson cards, the default)
and `neuron` (an experimental map of nodes). Every visitor picks their own on
the settings page; the choice is kept in a cookie of their browser. Nobody
signs in and nothing is stored on the server.

PORTAL_HOME_VIEW sets the layout that visitors see before they choose.
"""

import os

ALLOWED_HOME_VIEWS = ("cards", "neuron")
HOME_VIEW_COOKIE = "home_view"

_default = os.environ.get("PORTAL_HOME_VIEW", "").strip().lower()
DEFAULT_HOME_VIEW = _default if _default in ALLOWED_HOME_VIEWS else "cards"


def get_home_view(choice=None) -> str:
    """Return the visitor's choice if it is a known layout, otherwise the default."""
    return choice if choice in ALLOWED_HOME_VIEWS else DEFAULT_HOME_VIEW
