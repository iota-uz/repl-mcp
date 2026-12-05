"""Regression tests for MCPClientWrapper._run_async future cancellation (issue #7).

An interrupted (KeyboardInterrupt) owner-loop call must cancel the scheduled
future, otherwise the coroutine is orphaned on the shared owner loop and later
calls to the same server hang until a kernel restart.
"""

import asyncio

import pytest

from repl_mcp.mcp_client_wrapper import MCPClientWrapper


class _FakeLoop:
    def is_running(self):
        return True


def _wrapper_with(monkeypatch, future):
    monkeypatch.setattr(
        asyncio, "run_coroutine_threadsafe", lambda coro, loop: future
    )
    wrapper = MCPClientWrapper()
    wrapper._owner_loop = _FakeLoop()
    return wrapper


def test_run_async_cancels_on_timeout(monkeypatch):
    calls = {"cancel": 0}

    class Future:
        def result(self, timeout=None):
            raise TimeoutError()

        def cancel(self):
            calls["cancel"] += 1

    wrapper = _wrapper_with(monkeypatch, Future())
    with pytest.raises(TimeoutError):
        wrapper._run_async(object(), timeout=0.01)
    assert calls["cancel"] == 1


def test_run_async_cancels_on_keyboard_interrupt(monkeypatch):
    calls = {"cancel": 0}

    class Future:
        def result(self, timeout=None):
            raise KeyboardInterrupt()

        def cancel(self):
            calls["cancel"] += 1

    wrapper = _wrapper_with(monkeypatch, Future())
    with pytest.raises(KeyboardInterrupt):
        wrapper._run_async(object(), timeout=0.01)
    assert calls["cancel"] == 1


def test_run_async_does_not_cancel_on_success(monkeypatch):
    calls = {"cancel": 0, "result": 0}

    class Future:
        def result(self, timeout=None):
            calls["result"] += 1
            return "ok"

        def cancel(self):
            calls["cancel"] += 1

    wrapper = _wrapper_with(monkeypatch, Future())
    assert wrapper._run_async(object(), timeout=1.0) == "ok"
    assert calls["result"] == 1
    assert calls["cancel"] == 0
