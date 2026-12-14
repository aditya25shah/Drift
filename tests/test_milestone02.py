"""Tests for Drift Milestone 02: command parser."""

import pytest
from fastapi.testclient import TestClient

from drift.api import app
from drift.shell import DriftShell
from shell.parser import CommandParseError, parse_command


@pytest.mark.parametrize(
    ("raw_input", "expected"),
    [
        ("jump frontend", {"command": "jump", "arguments": ["frontend"]}),
        ('jump "My Projects"', {"command": "jump", "arguments": ["My Projects"]}),
        ("create my project", {"command": "create", "arguments": ["my", "project"]}),
        ('read "hello world.txt"', {"command": "read", "arguments": ["hello world.txt"]}),
        ('echo "Hello Drift"', {"command": "echo", "arguments": ["Hello Drift"]}),
        ("echo 'Hello Drift'", {"command": "echo", "arguments": ["Hello Drift"]}),
        ("explore", {"command": "explore", "arguments": []}),
        (
            '   create   my    "big project"   ',
            {"command": "create", "arguments": ["my", "big project"]},
        ),
    ],
)
def test_parse_command_valid_inputs(raw_input: str, expected: dict) -> None:
    """Parser splits tokens, preserves quoted strings, and handles extra whitespace."""
    assert parse_command(raw_input) == expected


@pytest.mark.parametrize("raw_input", ["", "   ", "\t", "  \n  "])
def test_parse_command_empty_or_whitespace(raw_input: str) -> None:
    """Empty and whitespace-only inputs return None."""
    assert parse_command(raw_input) is None


def test_parse_command_unclosed_quote_raises_parse_error() -> None:
    """Malformed quoting raises CommandParseError without executing anything."""
    with pytest.raises(CommandParseError):
        parse_command('read "unfinished')


def test_shell_and_api_handle_malformed_quoting_without_crashing() -> None:
    """DriftShell and FastAPI report syntax errors gracefully on unclosed quotes."""
    shell = DriftShell()
    result = shell.handle_command('read "unfinished')
    assert result.should_exit is False
    assert "syntax error" in result.output.lower()

    client = TestClient(app)
    res = client.post("/execute", json={"command": 'read "unfinished'})
    assert res.status_code == 200
    data = res.json()
    assert data["should_exit"] is False
    assert "syntax error" in data["output"].lower()
