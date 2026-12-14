"""Tests for Drift Milestone 03: command dispatcher and built-in commands."""

import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from drift.api import app
from drift.shell import DriftShell
from shell.builtins import register_builtins
from shell.dispatcher import CommandDispatcher, CommandResult


def test_help_is_generated_from_registry() -> None:
    """help lists all registered commands dynamically, including newly registered ones."""
    dispatcher = CommandDispatcher()
    register_builtins(dispatcher)

    initial_help = dispatcher.dispatch("help", [])
    assert initial_help.should_exit is False
    for name in ("help", "bye", "whereami", "jump", "ls", "read", "create", "nf", "clean"):
        assert name in initial_help.output

    dispatcher.register("ping", lambda _args: CommandResult(output="pong"), "Custom ping command")
    updated_help = dispatcher.dispatch("help", [])
    assert "ping" in updated_help.output
    assert "Custom ping command" in updated_help.output


def test_unknown_command_returns_helpful_error() -> None:
    """Unknown commands return a clear error without exiting."""
    shell = DriftShell()
    result = shell.handle_command("nonexistent")
    assert result.should_exit is False
    assert "command not found: nonexistent" in result.output
    assert "help" in result.output


def test_whereami_and_jump_change_process_cwd(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """jump changes the Drift process working directory, and whereami reflects it."""
    monkeypatch.chdir(tmp_path)
    sub = tmp_path / "My Projects"
    sub.mkdir()

    shell = DriftShell()
    assert shell.handle_command("whereami").output == str(tmp_path)

    jump_res = shell.handle_command('jump "My Projects"')
    assert jump_res.should_exit is False
    assert os.getcwd() == str(sub)
    assert shell.handle_command("whereami").output == str(sub)


def test_create_nf_ls_and_read(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """create, nf, ls, and read operate on the filesystem as expected."""
    monkeypatch.chdir(tmp_path)
    shell = DriftShell()

    assert shell.handle_command("ls").output == "(empty directory)"

    create_res = shell.handle_command("create frontend")
    assert "Created directory: frontend" in create_res.output
    assert (tmp_path / "frontend").is_dir()

    nf_res = shell.handle_command('nf "hello world.txt"')
    assert "Created file: hello world.txt" in nf_res.output
    file_path = tmp_path / "hello world.txt"
    assert file_path.is_file()
    file_path.write_text("Hello Drift!", encoding="utf-8")

    ls_res = shell.handle_command("ls")
    assert ls_res.output.splitlines() == ["frontend/", "hello world.txt"]

    read_res = shell.handle_command('read "hello world.txt"')
    assert read_res.output == "Hello Drift!"


def test_argument_validation_and_filesystem_errors(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Missing args, extra args, and missing paths/files produce clear errors."""
    monkeypatch.chdir(tmp_path)
    shell = DriftShell()

    assert "Usage: jump <path>" in shell.handle_command("jump").output
    assert "Usage: jump <path>" in shell.handle_command("jump a b").output
    assert "directory not found" in shell.handle_command("jump missing_dir").output

    assert "Usage: read <file>" in shell.handle_command("read").output
    assert "file not found" in shell.handle_command("read missing.txt").output

    assert "Usage: create <name>" in shell.handle_command("create").output
    assert "Usage: nf <name>" in shell.handle_command("nf").output
    assert "Usage: help" in shell.handle_command("help extra").output
    assert "Usage: bye" in shell.handle_command("bye extra").output
    assert "Usage: whereami" in shell.handle_command("whereami extra").output
    assert "Usage: ls" in shell.handle_command("ls extra").output
    assert "Usage: clean" in shell.handle_command("clean extra").output


def test_clean_and_bye_via_shell_and_fastapi() -> None:
    """clean clears the terminal and bye exits cleanly through shell and FastAPI."""
    shell = DriftShell()
    assert shell.handle_command("clean").output == "\033[2J\033[H"

    client = TestClient(app)
    help_res = client.post("/execute", json={"command": "help"})
    assert help_res.status_code == 200
    assert "Available commands:" in help_res.json()["output"]

    bye_res = client.post("/execute", json={"command": "bye"})
    assert bye_res.status_code == 200
    assert bye_res.json()["should_exit"] is True


def test_whoami_and_kaunhumain(monkeypatch: pytest.MonkeyPatch) -> None:
    """whoami and kaunhumain both print the current user and validate arguments."""
    monkeypatch.setattr("getpass.getuser", lambda: "aditya")
    shell = DriftShell()

    assert shell.handle_command("whoami").output == "aditya"
    assert shell.handle_command("kaunhumain").output == "aditya"
    assert "Usage: whoami" in shell.handle_command("whoami extra").output
    assert "Usage: kaunhumain" in shell.handle_command("kaunhumain extra").output

    help_output = shell.handle_command("help").output
    assert "whoami" in help_output
    assert "kaunhumain" in help_output
