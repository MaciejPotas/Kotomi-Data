"""Compatibility entrypoint for the Lessons quiz package.

Platform-neutral Lesson behavior lives in :mod:`logic`, while the Kivy
presentation lives in :mod:`mobile`. This module preserves the public API and
entrypoint used by Desktop, Mobile, Pydroid, and quiz updates.
"""

from __future__ import annotations

from pathlib import Path
import sys


SCRIPT_DIR = Path(__file__).resolve().parent
INSTALL_ROOT = SCRIPT_DIR.parents[1]
if str(INSTALL_ROOT) not in sys.path:
    sys.path.insert(0, str(INSTALL_ROOT))

from apps.lessons import logic as _logic
from apps.lessons.logic import *

__all__ = [*_logic.__all__, "create_app_class", "create_embedded_controller", "main"]


# Preserve explicit imports of historical adapter attributes. Probes for
# unknown names, __path__ and __all__ must never initialize presentation.
_ADAPTER_EXPORTS = frozenset("""
    ANSWER_SCRIPTS Dict FONTS_DIR FocusRequest JAPANESE_FONT MOBILE_BUTTON_BACKGROUND
    MOBILE_BUTTON_TEXT MOBILE_CORRECT_BACKGROUND MOBILE_FONT MOBILE_QUIZ_LAYOUT
    MOBILE_WRONG_BACKGROUND MobileMultiSelection MobileReviewInputMixin OptionState
    Optional POLISH_FONT PREFERRED_JAPANESE_ANSWER SelectionPickerBinding
    app_icon_png_path apply_kivy_window_icon apply_quiz_button_fonts
    configure_quiz_controller configure_windows_app_id copy displayed_answer
    load_instruction_runtime mobile_error_text mobile_font_path mobile_text
    number_setting open_selection_picker open_settings_panel prepare_sentence_setup
    quiz_button_font_size run_calculation run_loading_preparation run_preparation
    scaled_button_height settings_path size_setting style_settings_action threading uuid4
    verified_single_line_font_size
""".split())


def _mobile_adapter():
    from apps.lessons import mobile
    return mobile


def create_app_class():
    return _mobile_adapter().build_app_class()


def create_embedded_controller():
    controller = create_app_class()()
    controller.embedded_mode = True
    return controller


def main() -> int:
    try:
        app_class = create_app_class()
    except ImportError as error:
        print(f"Lessons requires the Mobile adapter and Kivy (Pydroid 3): {error}")
        return 1
    app_class().run()
    return 0


def __getattr__(name: str):
    if hasattr(_logic, name):
        return getattr(_logic, name)
    if name == "_mobile":
        return _mobile_adapter()
    if name in _ADAPTER_EXPORTS:
        return getattr(_mobile_adapter(), name)
    raise AttributeError(name)


if __name__ == "__main__":
    raise SystemExit(main())
