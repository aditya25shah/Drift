"""Command registry and dispatcher for the Drift shell."""

from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class CommandResult:
    """Result of executing a single shell command."""

    output: str = ""
    should_exit: bool = False


CommandHandler = Callable[[list[str]], CommandResult]


@dataclass(frozen=True)
class CommandEntry:
    """Metadata and handler for a registered shell command."""

    name: str
    handler: CommandHandler
    description: str
    usage: str


class CommandDispatcher:
    """Registry that maps command names to their handlers and dispatches calls."""

    def __init__(self) -> None:
        self._registry: dict[str, CommandEntry] = {}

    def register(
        self,
        name: str,
        handler: CommandHandler,
        description: str,
        usage: str | None = None,
    ) -> None:
        """Register a command handler with its description and usage string."""
        self._registry[name] = CommandEntry(
            name=name,
            handler=handler,
            description=description,
            usage=usage or name,
        )

    def registered_commands(self) -> list[CommandEntry]:
        """Return all registered commands in registration order."""
        return list(self._registry.values())

    def dispatch(self, command_name: str, arguments: list[str]) -> CommandResult:
        """Look up a command by name and invoke it with the given arguments."""
        entry = self._registry.get(command_name)
        if entry is None:
            return CommandResult(
                output=(
                    f"drift: command not found: {command_name}. "
                    "Type 'help' to see available commands."
                ),
                should_exit=False,
            )
        return entry.handler(arguments)
