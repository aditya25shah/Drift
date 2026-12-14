"""FastAPI interface for the Drift shell."""

from fastapi import FastAPI
from pydantic import BaseModel

from drift.shell import DriftShell


class CommandRequest(BaseModel):
    """Request payload for executing a Drift command."""

    command: str


class CommandResponse(BaseModel):
    """Response payload returned after executing a Drift command."""

    output: str
    should_exit: bool
    prompt: str


class ShellInfoResponse(BaseModel):
    """Metadata describing the Drift shell session."""

    name: str
    banner: str
    prompt: str


def create_app(shell: DriftShell | None = None) -> FastAPI:
    """Create and configure the FastAPI application for Drift."""
    active_shell = shell or DriftShell()
    fastapi_app = FastAPI(title="Drift Shell API", version="0.1.0")

    @fastapi_app.get("/", response_model=ShellInfoResponse)
    def get_shell_info() -> ShellInfoResponse:
        """Return the welcome banner and prompt configuration."""
        return ShellInfoResponse(
            name="Drift",
            banner=active_shell.banner,
            prompt=active_shell.prompt,
        )

    @fastapi_app.post("/execute", response_model=CommandResponse)
    def execute_command(payload: CommandRequest) -> CommandResponse:
        """Execute a shell command through DriftShell."""
        result = active_shell.handle_command(payload.command)
        return CommandResponse(
            output=result.output,
            should_exit=result.should_exit,
            prompt=active_shell.prompt,
        )

    return fastapi_app


app = create_app()
