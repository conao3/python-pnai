<p align="center"><img src="docs/assets/banner.png" alt="pnai: A tiny REPL that runs shell commands and wraps each result in a Pydantic model" width="880"></p>

<p align="center"><strong>A tiny REPL that runs shell commands and wraps each result in a Pydantic model</strong></p>

<p align="center"><a href="https://github.com/conao3/python-pnai/stargazers"><img src="https://img.shields.io/github/stars/conao3/python-pnai?style=flat" alt="GitHub stars"></a></p>

<p align="center"><a href="#installation">Install</a> | <a href="#usage">Usage</a> | <a href="#license">License</a></p>

<h1>pnai</h1>

A minimal REPL for executing shell commands with structured results.

## Overview

pnai provides a simple Read-Eval-Print Loop interface for running shell commands. It wraps command execution in Pydantic models, giving you structured access to subprocess results.

## Installation

```bash
pip install pnai
```

Or with Poetry:

```bash
poetry add pnai
```

## Usage

Start the REPL with either installed entry point:

```bash
pnai
python -m pnai
```

Then enter a shell command at the prompt:

```text
pnai> echo "Hello, World!"
Hello, World!
pnai> pwd
```

Blank lines are ignored. Each command starts a separate shell, so changes from
`cd` or `export` do not carry over to the next prompt. A nonzero exit status
does not end the session. Exit with Ctrl+C or Ctrl+D (Ctrl+Z then Enter for EOF
on Windows).

Use `pnai --status` to show each command's exit status on stderr. For example,
`exit 7` shows `[exit 7]` and returns to the prompt. Command output still
streams to its usual destination.

## Python API

Use `pnai.rep.eval_` to get a Pydantic `Result` wrapping a
`subprocess.CompletedProcess`:

```python
from pnai.rep import eval_

result = eval_("echo Hello", capture_output=True)
print(result.proc.returncode)       # 0
print(result.proc.stdout.strip())   # b'Hello'
print(result.proc.stderr)           # b''
```

Without `capture_output=True`, the command inherits stdout and stderr and the
corresponding result fields are `None`. With capture enabled, the fields
contain raw bytes, including `b""` for an empty stream. A nonzero exit status
is returned rather than raised. `pnai.rep.rep` accepts the same capture option
and returns a string representation instead of the model.

pnai runs shell syntax as entered. Only pass commands you trust; do not build
command strings from untrusted input.

## Requirements and tests

- Python 3.11+
- Pydantic >=2.14.3,<3

With the package and its dependencies installed, run the offline test suite
using the standard library:

```bash
python -m unittest discover -s tests -v
```

## License

Apache-2.0
