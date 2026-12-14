"""Tests for the Drift Tkinter desktop GUI."""

import tkinter as tk
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from drift.gui import DriftDesktopApp
from drift.shell import WELCOME_BANNER, DriftShell


@pytest.fixture
def gui_app() -> DriftDesktopApp:
    """Create a headless/withdrawn DriftDesktopApp instance for testing."""
    root = tk.Tk()
    root.withdraw()
    app = DriftDesktopApp(root, shell=DriftShell())
    yield app
    try:
        app.root.destroy()
    except tk.TclError:
        pass


def test_gui_displays_banner_and_executes_commands(
    gui_app: DriftDesktopApp, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """GUI displays the welcome banner, runs commands, and updates the CWD header."""
    monkeypatch.chdir(tmp_path)
    sub = tmp_path / "frontend"
    sub.mkdir()

    content = gui_app.output_area.get("1.0", tk.END)
    assert WELCOME_BANNER in content

    gui_app.input_var.set("jump frontend")
    gui_app._on_submit(MagicMock())

    assert gui_app.cwd_var.get() == str(sub)
    assert str(sub) in gui_app.output_area.get("1.0", tk.END)


def test_gui_clean_and_history_navigation(gui_app: DriftDesktopApp) -> None:
    """clean clears the output area, and Up/Down navigate command history."""
    gui_app.input_var.set("whereami")
    gui_app._on_submit(MagicMock())
    gui_app.input_var.set("help")
    gui_app._on_submit(MagicMock())

    gui_app._on_history_up(MagicMock())
    assert gui_app.input_var.get() == "help"
    gui_app._on_history_up(MagicMock())
    assert gui_app.input_var.get() == "whereami"
    gui_app._on_history_down(MagicMock())
    assert gui_app.input_var.get() == "help"
    gui_app._on_history_down(MagicMock())
    assert gui_app.input_var.get() == ""

    gui_app.input_var.set("clean")
    gui_app._on_submit(MagicMock())
    assert gui_app.output_area.get("1.0", tk.END).strip() == ""


def test_gui_ctrl_c_and_bye(gui_app: DriftDesktopApp) -> None:
    """Ctrl+C prints a hint without closing, and bye closes the window."""
    gui_app.input_var.set("something")
    gui_app._on_interrupt(MagicMock())
    assert gui_app.input_var.get() == ""
    assert "Use 'bye' to exit." in gui_app.output_area.get("1.0", tk.END)
    assert gui_app.root.winfo_exists()

    gui_app.input_var.set("bye")
    gui_app._on_submit(MagicMock())
    with pytest.raises(tk.TclError):
        gui_app.root.winfo_exists()
