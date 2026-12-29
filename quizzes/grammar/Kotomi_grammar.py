"""Compatibility entrypoint for the Grammar quiz package.

The platform-neutral profile and engine live in :mod:`logic`. Mobile rendering
is delegated through :mod:`mobile`. This wrapper preserves the public API used
by Desktop, Mobile, Pydroid, the registry, and existing quiz packages.
"""

from __future__ import annotations

from copy import deepcopy as _deepcopy
from pathlib import Path
import sys


SCRIPT_DIR = Path(__file__).resolve().parent
INSTALL_ROOT = SCRIPT_DIR.parents[1]
if str(INSTALL_ROOT) not in sys.path:
    sys.path.insert(0, str(INSTALL_ROOT))

from apps.grammar import logic as _logic
from apps.grammar.logic import *


_PROFILE_EXPORTS = (
    "ACTIVE_QUIZ_ID", "SETTINGS_FILENAME",
    "PATTERN_LABELS", "SUPPORTED_PATTERNS", "PATTERN_EXPANSIONS",
    "SUPPORTS_NUMERIC_QUANTITY_RANGE", "SUPPORTS_WORD_CHAINS",
    "QUICK_FILTERS", "REQUIRED_FILTER_GROUPS", "LEGACY_FILTER_BOUNDS",
    "MOBILE_APP_TITLE", "MOBILE_SUBTITLE", "MOBILE_SETTINGS_TITLE", "MOBILE_HELP_SECTIONS",
)


def _sync_profile_exports() -> None:
    """Bind the classes, paths and metadata to one consistent snapshot."""
    global _policy
    _policy = _logic.snapshot_quiz_policy()
    for name in (*_PROFILE_EXPORTS, "QUIZ_SETTINGS_CLASS", "QUIZ_ENGINE_CLASS",
                 "SETTINGS_STORE_CLASS", "quiz_settings_path"):
        globals()[name] = getattr(_policy, name)


def configure_quiz_profile(quiz_id: str, *, project=None) -> None:
    _logic.configure_quiz_profile(quiz_id, project=project)
    _sync_profile_exports()


def snapshot_quiz_policy():
    """Copy this entrypoint's profile even if another caller reconfigured logic."""
    return _deepcopy(_policy)


def _mobile_adapter():
    from apps.grammar import mobile
    return mobile


def create_app_class():
    return _mobile_adapter().create_app_class(_policy)


def create_embedded_controller():
    return _mobile_adapter().create_embedded_controller(_policy)


def main() -> int:
    try:
        adapter = _mobile_adapter()
    except ImportError as error:
        print(f"Grammar requires the Mobile adapter and Kivy: {error}")
        return 1
    return adapter.main(_policy)


def __getattr__(name: str):
    if hasattr(_logic, name):
        return getattr(_logic, name)
    if name == "_mobile":
        return _mobile_adapter()
    raise AttributeError(name)


_sync_profile_exports()

__all__ = [
    *getattr(_logic, "__all__", ()),
    "create_app_class",
    "create_embedded_controller",
    "main",
]


if __name__ == "__main__":
    raise SystemExit(main())
