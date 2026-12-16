"""Read, evaluate, and format shell command results."""

import subprocess

from . import types


def read_(arg: str) -> str:
    """Pass the shell command through unchanged."""
    return arg


def eval_(arg: str, *, capture_output: bool = False) -> types.Result:
    """Run a trusted shell command, optionally capturing stdout and stderr as bytes."""
    proc = subprocess.run(arg, shell=True, capture_output=capture_output)
    return types.Result(proc=proc)


def print_(arg: types.Result) -> str:
    """Return a string representation of a process result."""
    return str(arg)


def rep(arg: str, *, capture_output: bool = False) -> str:
    """Run a trusted shell command and return its formatted result."""
    return print_(eval_(read_(arg), capture_output=capture_output))
