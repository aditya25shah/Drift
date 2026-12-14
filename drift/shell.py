"""Core interactive shell engine for Drift."""

from typing import Callable

from shell.builtins import register_builtins
from shell.dispatcher import CommandDispatcher, CommandResult
from shell.parser import CommandParseError, parse_command


WELCOME_BANNER = """\
========================================
        Welcome to Drift Shell
  Type 'bye' to exit the shell.
========================================"""

PROMPT = "drift > "


class DriftShell:
    """Interactive Drift shell REPL and command processor."""

    def __init__(
        self,
        banner: str = WELCOME_BANNER,
        prompt: str = PROMPT,
        dispatcher: CommandDispatcher | None = None,
    ) -> None:
        self.banner = banner
        self.prompt = prompt
        if dispatcher is None:
            dispatcher = CommandDispatcher()
            register_builtins(dispatcher)
        self.dispatcher = dispatcher

    def handle_command(self, raw_input: str) -> CommandResult:
        """Process a single line of user input and return a CommandResult."""
        try:
            parsed = parse_command(raw_input)
        except CommandParseError as exc:
            return CommandResult(
                output=f"drift: syntax error: {exc}",
                should_exit=False,
            )

        if parsed is None:
            return CommandResult()

        return self.dispatcher.dispatch(parsed["command"], parsed["arguments"])

    def run(
        self,
        input_fn: Callable[[str], str] = input,
        output_fn: Callable[[str], None] = print,
    ) -> int:
        """Run the interactive shell loop until exit."""
        output_fn(self.banner)

        while True:
            try:
                raw_input = input_fn(self.prompt)
            except KeyboardInterrupt:
                output_fn("\nUse 'bye' to exit.")
                continue
            except EOFError:
                output_fn("\nGoodbye!")
                break

            result = self.handle_command(raw_input)
            if result.output:
                output_fn(result.output)
            if result.should_exit:
                break

        return 0
