"""Command parser for the Drift shell."""

import shlex
from typing import TypedDict


class ParsedCommand(TypedDict):
    """Structured representation of a parsed user command."""

    command: str
    arguments: list[str]


class CommandParseError(ValueError):
    """Raised when raw user input cannot be tokenized due to syntax errors."""


def parse_command(raw_input: str) -> ParsedCommand | None:
    """Parse raw shell input into a structured command and argument list.

    Returns None for empty or whitespace-only input.
    Raises CommandParseError on malformed quoting or escape sequences.
    """
    if not raw_input or not raw_input.strip():
        return None

    try:
        tokens = shlex.split(raw_input)
    except ValueError as exc:
        raise CommandParseError(str(exc)) from exc

    if not tokens:
        return None

    return {
        "command": tokens[0],
        "arguments": tokens[1:],
    }
