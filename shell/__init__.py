"""Shell parsing, dispatching, and built-in commands for Drift."""

from shell.builtins import register_builtins
from shell.dispatcher import CommandDispatcher, CommandEntry, CommandResult
from shell.parser import CommandParseError, ParsedCommand, parse_command

__all__ = [
    "CommandDispatcher",
    "CommandEntry",
    "CommandParseError",
    "CommandResult",
    "ParsedCommand",
    "parse_command",
    "register_builtins",
]
