"""Built-in commands for the Drift shell."""

import getpass
import os
from pathlib import Path

from shell.dispatcher import CommandDispatcher, CommandResult


def _validate_arg_count(args: list[str], expected: int, usage: str) -> CommandResult | None:
    """Return an error CommandResult if argument count does not match expected."""
    if len(args) != expected:
        label = "Missing argument" if len(args) < expected else "Too many arguments"
        return CommandResult(output=f"drift: {label}. Usage: {usage}")
    return None


def cmd_bye(args: list[str]) -> CommandResult:
    """Exit the Drift shell."""
    if err := _validate_arg_count(args, 0, "bye"):
        return err
    return CommandResult(output="Goodbye!", should_exit=True)


def cmd_whereami(args: list[str]) -> CommandResult:
    """Print the current working directory."""
    if err := _validate_arg_count(args, 0, "whereami"):
        return err
    return CommandResult(output=os.getcwd())


def cmd_jump(args: list[str]) -> CommandResult:
    """Change the current working directory of the Drift process."""
    if err := _validate_arg_count(args, 1, "jump <path>"):
        return err

    target = Path(args[0]).expanduser()
    try:
        os.chdir(target)
    except FileNotFoundError:
        return CommandResult(output=f"drift: jump: directory not found: {args[0]}")
    except NotADirectoryError:
        return CommandResult(output=f"drift: jump: not a directory: {args[0]}")
    except PermissionError:
        return CommandResult(output=f"drift: jump: permission denied: {args[0]}")
    except OSError as exc:
        return CommandResult(output=f"drift: jump: {exc}")

    return CommandResult(output=os.getcwd())


def cmd_ls(args: list[str]) -> CommandResult:
    """List contents of the current working directory."""
    if err := _validate_arg_count(args, 0, "ls"):
        return err

    cwd = Path(os.getcwd())
    try:
        entries = sorted(cwd.iterdir(), key=lambda p: p.name.lower())
    except PermissionError:
        return CommandResult(output=f"drift: ls: permission denied: {cwd}")
    except OSError as exc:
        return CommandResult(output=f"drift: ls: {exc}")

    if not entries:
        return CommandResult(output="(empty directory)")

    lines = [f"{entry.name}/" if entry.is_dir() else entry.name for entry in entries]
    return CommandResult(output="\n".join(lines))


def cmd_read(args: list[str]) -> CommandResult:
    """Display the contents of a text file."""
    if err := _validate_arg_count(args, 1, "read <file>"):
        return err

    target = Path(args[0])
    try:
        content = target.read_text(encoding="utf-8")
    except FileNotFoundError:
        return CommandResult(output=f"drift: read: file not found: {args[0]}")
    except IsADirectoryError:
        return CommandResult(output=f"drift: read: is a directory: {args[0]}")
    except PermissionError:
        return CommandResult(output=f"drift: read: permission denied: {args[0]}")
    except UnicodeDecodeError:
        return CommandResult(output=f"drift: read: cannot display binary or non-UTF-8 file: {args[0]}")
    except OSError as exc:
        return CommandResult(output=f"drift: read: {exc}")

    return CommandResult(output=content)


def cmd_create(args: list[str]) -> CommandResult:
    """Create a new directory."""
    if err := _validate_arg_count(args, 1, "create <name>"):
        return err

    target = Path(args[0])
    try:
        target.mkdir()
    except FileExistsError:
        return CommandResult(output=f"drift: create: already exists: {args[0]}")
    except FileNotFoundError:
        return CommandResult(output=f"drift: create: parent directory not found: {args[0]}")
    except PermissionError:
        return CommandResult(output=f"drift: create: permission denied: {args[0]}")
    except OSError as exc:
        return CommandResult(output=f"drift: create: {exc}")

    return CommandResult(output=f"Created directory: {args[0]}")


def cmd_nf(args: list[str]) -> CommandResult:
    """Create a new empty file."""
    if err := _validate_arg_count(args, 1, "nf <name>"):
        return err

    target = Path(args[0])
    try:
        target.touch(exist_ok=False)
    except FileExistsError:
        return CommandResult(output=f"drift: nf: already exists: {args[0]}")
    except FileNotFoundError:
        return CommandResult(output=f"drift: nf: parent directory not found: {args[0]}")
    except IsADirectoryError:
        return CommandResult(output=f"drift: nf: is a directory: {args[0]}")
    except PermissionError:
        return CommandResult(output=f"drift: nf: permission denied: {args[0]}")
    except OSError as exc:
        return CommandResult(output=f"drift: nf: {exc}")

    return CommandResult(output=f"Created file: {args[0]}")


def cmd_clean(args: list[str]) -> CommandResult:
    """Clear the terminal screen."""
    if err := _validate_arg_count(args, 0, "clean"):
        return err
    return CommandResult(output="\033[2J\033[H")


def _make_whoami_handler(command_name: str):
    """Create a handler that prints the current user's name."""

    def _handler(args: list[str]) -> CommandResult:
        if err := _validate_arg_count(args, 0, command_name):
            return err
        return CommandResult(output=getpass.getuser())

    return _handler


def register_builtins(dispatcher: CommandDispatcher) -> None:
    """Register all built-in Drift commands on the given dispatcher."""

    def cmd_help(args: list[str]) -> CommandResult:
        if err := _validate_arg_count(args, 0, "help"):
            return err
        commands = dispatcher.registered_commands()
        width = max((len(entry.usage) for entry in commands), default=10)
        lines = ["Available commands:"]
        for entry in commands:
            lines.append(f"  {entry.usage:<{width}}  {entry.description}")
        return CommandResult(output="\n".join(lines))

    dispatcher.register("help", cmd_help, "List available commands", "help")
    dispatcher.register("bye", cmd_bye, "Exit Drift", "bye")
    dispatcher.register("whereami", cmd_whereami, "Print current working directory", "whereami")
    dispatcher.register("jump", cmd_jump, "Change current working directory", "jump <path>")
    dispatcher.register("ls", cmd_ls, "List directory contents", "ls")
    dispatcher.register("read", cmd_read, "Display a text file", "read <file>")
    dispatcher.register("create", cmd_create, "Create a directory", "create <name>")
    dispatcher.register("nf", cmd_nf, "Create a file", "nf <name>")
    dispatcher.register("clean", cmd_clean, "Clear the terminal", "clean")
    dispatcher.register("whoami", _make_whoami_handler("whoami"), "Print current username", "whoami")
    dispatcher.register(
        "kaunhumain",
        _make_whoami_handler("kaunhumain"),
        "Print current username (alias for whoami)",
        "kaunhumain",
    )
