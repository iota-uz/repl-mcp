"""Issue #6: helper-internal traceback frames must not leak into REPL errors."""

from repl_mcp.repl_engine import _format_repl_traceback
from repl_mcp.utilities.shell import sh


def test_helper_internal_frames_are_stripped():
    try:
        exec(compile("sh('exit 7')", "<repl>", "exec"), {"sh": sh})
    except Exception as exc:  # ShellError (RuntimeError)
        formatted = _format_repl_traceback(exc)
    else:
        raise AssertionError("sh('exit 7') should raise")

    assert '"<repl>"' in formatted
    assert "utilities/shell.py" not in formatted
    assert "ShellError" in formatted
