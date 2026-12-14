"""Native desktop GUI window for the Drift shell using Tkinter."""

import os
import tkinter as tk
from tkinter import scrolledtext

from drift.shell import DriftShell

CLEAR_SEQUENCE = "\033[2J\033[H"

BG_COLOR = "#0f172a"
PANEL_COLOR = "#1e293b"
TEXT_COLOR = "#e2e8f0"
ACCENT_COLOR = "#38bdf8"
MUTED_COLOR = "#94a3b8"
FONT_FAMILY = "Consolas"


class DriftDesktopApp:
    """Standalone desktop window wrapping DriftShell."""

    def __init__(self, root: tk.Tk, shell: DriftShell | None = None) -> None:
        self.root = root
        self.shell = shell or DriftShell()
        self.history: list[str] = []
        self.history_index = 0

        self.root.title("Drift Shell")
        self.root.geometry("820x520")
        self.root.minsize(520, 340)
        self.root.configure(bg=BG_COLOR)

        self._build_ui()
        self._append_output(self.shell.banner)
        self._refresh_cwd()
        self.input_entry.focus_set()

    def _build_ui(self) -> None:
        header = tk.Frame(self.root, bg=PANEL_COLOR, padx=12, pady=8)
        header.pack(fill=tk.X)

        title_label = tk.Label(
            header,
            text="DRIFT",
            bg=PANEL_COLOR,
            fg=ACCENT_COLOR,
            font=(FONT_FAMILY, 11, "bold"),
        )
        title_label.pack(side=tk.LEFT)

        self.cwd_var = tk.StringVar()
        cwd_label = tk.Label(
            header,
            textvariable=self.cwd_var,
            bg=PANEL_COLOR,
            fg=MUTED_COLOR,
            font=(FONT_FAMILY, 10),
        )
        cwd_label.pack(side=tk.RIGHT)

        self.output_area = scrolledtext.ScrolledText(
            self.root,
            bg=BG_COLOR,
            fg=TEXT_COLOR,
            insertbackground=ACCENT_COLOR,
            font=(FONT_FAMILY, 11),
            relief=tk.FLAT,
            padx=12,
            pady=10,
            wrap=tk.WORD,
            state=tk.DISABLED,
        )
        self.output_area.pack(fill=tk.BOTH, expand=True)

        input_bar = tk.Frame(self.root, bg=PANEL_COLOR, padx=12, pady=10)
        input_bar.pack(fill=tk.X)

        prompt_label = tk.Label(
            input_bar,
            text=self.shell.prompt,
            bg=PANEL_COLOR,
            fg=ACCENT_COLOR,
            font=(FONT_FAMILY, 11, "bold"),
        )
        prompt_label.pack(side=tk.LEFT)

        self.input_var = tk.StringVar()
        self.input_entry = tk.Entry(
            input_bar,
            textvariable=self.input_var,
            bg=PANEL_COLOR,
            fg=TEXT_COLOR,
            insertbackground=ACCENT_COLOR,
            font=(FONT_FAMILY, 11),
            relief=tk.FLAT,
        )
        self.input_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.input_entry.bind("<Return>", self._on_submit)
        self.input_entry.bind("<Up>", self._on_history_up)
        self.input_entry.bind("<Down>", self._on_history_down)
        self.input_entry.bind("<Control-c>", self._on_interrupt)

    def _refresh_cwd(self) -> None:
        self.cwd_var.set(os.getcwd())

    def _append_output(self, text: str) -> None:
        self.output_area.configure(state=tk.NORMAL)
        self.output_area.insert(tk.END, f"{text}\n")
        self.output_area.see(tk.END)
        self.output_area.configure(state=tk.DISABLED)

    def _clear_output(self) -> None:
        self.output_area.configure(state=tk.NORMAL)
        self.output_area.delete("1.0", tk.END)
        self.output_area.configure(state=tk.DISABLED)

    def _on_submit(self, _event: tk.Event) -> str:
        raw_input = self.input_var.get()
        self.input_var.set("")

        self._append_output(f"{self.shell.prompt}{raw_input}")
        if raw_input.strip():
            self.history.append(raw_input)
        self.history_index = len(self.history)

        result = self.shell.handle_command(raw_input)
        self._refresh_cwd()

        if result.output == CLEAR_SEQUENCE:
            self._clear_output()
        elif result.output:
            self._append_output(result.output)

        if result.should_exit:
            self.root.destroy()

        return "break"

    def _on_history_up(self, _event: tk.Event) -> str:
        if self.history and self.history_index > 0:
            self.history_index -= 1
            self.input_var.set(self.history[self.history_index])
            self.input_entry.icursor(tk.END)
        return "break"

    def _on_history_down(self, _event: tk.Event) -> str:
        if self.history_index < len(self.history) - 1:
            self.history_index += 1
            self.input_var.set(self.history[self.history_index])
            self.input_entry.icursor(tk.END)
        else:
            self.history_index = len(self.history)
            self.input_var.set("")
        return "break"

    def _on_interrupt(self, _event: tk.Event) -> str:
        self.input_var.set("")
        self._append_output("^C\nUse 'bye' to exit.")
        return "break"


def launch_gui(shell: DriftShell | None = None) -> int:
    """Launch the Drift desktop GUI window."""
    root = tk.Tk()
    DriftDesktopApp(root, shell=shell)
    root.mainloop()
    return 0
