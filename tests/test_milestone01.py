"""Tests for Drift Milestone 01: launch, prompt, empty input, Ctrl+C, and exit."""

from fastapi.testclient import TestClient

from drift.api import app
from drift.shell import PROMPT, WELCOME_BANNER, DriftShell


def test_displays_welcome_banner_and_exits_on_bye() -> None:
    """Shell displays welcome banner, prompts with 'drift > ', and exits on 'bye'."""
    prompts: list[str] = []
    outputs: list[str] = []
    inputs = iter(["bye"])

    def fake_input(prompt: str) -> str:
        prompts.append(prompt)
        return next(inputs)

    exit_code = DriftShell().run(input_fn=fake_input, output_fn=outputs.append)

    assert exit_code == 0
    assert outputs[0] == WELCOME_BANNER
    assert prompts == [PROMPT]
    assert outputs[-1] == "Goodbye!"


def test_handles_empty_input_and_continues_loop() -> None:
    """Empty and whitespace-only inputs do not crash and re-prompt with 'drift > '."""
    prompts: list[str] = []
    outputs: list[str] = []
    inputs = iter(["", "   ", "\t", "bye"])

    def fake_input(prompt: str) -> str:
        prompts.append(prompt)
        return next(inputs)

    exit_code = DriftShell().run(input_fn=fake_input, output_fn=outputs.append)

    assert exit_code == 0
    assert prompts == [PROMPT, PROMPT, PROMPT, PROMPT]
    assert outputs == [WELCOME_BANNER, "Goodbye!"]


def test_handles_ctrl_c_gracefully() -> None:
    """KeyboardInterrupt (Ctrl+C) is caught without crashing and returns to prompt."""
    prompts: list[str] = []
    outputs: list[str] = []
    events = iter([KeyboardInterrupt(), "bye"])

    def fake_input(prompt: str) -> str:
        prompts.append(prompt)
        event = next(events)
        if isinstance(event, BaseException):
            raise event
        return event

    exit_code = DriftShell().run(input_fn=fake_input, output_fn=outputs.append)

    assert exit_code == 0
    assert prompts == [PROMPT, PROMPT]
    assert any("bye" in line.lower() for line in outputs[1:-1])
    assert outputs[-1] == "Goodbye!"


def test_handles_eof_gracefully() -> None:
    """EOFError exits cleanly without crashing."""
    outputs: list[str] = []

    def fake_input(_prompt: str) -> str:
        raise EOFError()

    exit_code = DriftShell().run(input_fn=fake_input, output_fn=outputs.append)

    assert exit_code == 0
    assert outputs[0] == WELCOME_BANNER
    assert "Goodbye!" in outputs[-1]


def test_fastapi_endpoints() -> None:
    """FastAPI endpoints expose welcome banner, prompt, empty input, and bye exit."""
    client = TestClient(app)

    info_res = client.get("/")
    assert info_res.status_code == 200
    info_data = info_res.json()
    assert info_data["name"] == "Drift"
    assert info_data["banner"] == WELCOME_BANNER
    assert info_data["prompt"] == PROMPT

    empty_res = client.post("/execute", json={"command": "   "})
    assert empty_res.status_code == 200
    assert empty_res.json() == {"output": "", "should_exit": False, "prompt": PROMPT}

    bye_res = client.post("/execute", json={"command": "bye"})
    assert bye_res.status_code == 200
    assert bye_res.json() == {"output": "Goodbye!", "should_exit": True, "prompt": PROMPT}
