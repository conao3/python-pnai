<p align="center"><img src="docs/assets/banner.png" alt="pnai: A tiny REPL that runs shell commands and wraps each result in a Pydantic model" width="880"></p>
<p align="center"><strong>A tiny REPL that runs shell commands and wraps each result in a Pydantic model</strong></p>
<p align="center"><a href="LICENSE"><img src="https://img.shields.io/github/license/conao3/python-pnai" alt="License"></a> <a href="https://github.com/conao3/python-pnai/stargazers"><img src="https://img.shields.io/github/stars/conao3/python-pnai?style=flat" alt="GitHub stars"></a></p>
<p align="center"><a href="#installation">Install</a> | <a href="#usage">Usage</a> | <a href="#license">License</a></p>

Running shell commands from Python leaves you juggling raw `subprocess.CompletedProcess` objects and ad-hoc command loops. `pnai` gives you an interactive shell REPL and a small Python API that wraps every command execution in a typed Pydantic `Result` model.

## Installation

Install `pnai` from PyPI:

```bash
pip install pnai
```

## Usage

### Interactive REPL

Start the REPL from the command line or as a module:

```bash
pnai
# or
python -m pnai
```

Pass `--status` to print the exit status after each command:

```bash
pnai --status
```

```text
> echo Hello
Hello
status: 0
>
```

### Python API

Call `eval_` directly to execute a shell command and inspect the Pydantic `Result` object:

```python
from pnai.rep import eval_

result = eval_("echo Hello", capture_output=True)
print(result.proc.returncode)  # 0
print(result.proc.stdout)      # b'Hello\n'
```

## Behavior and Caveats

- Each command runs in a fresh shell process, so directory changes (`cd`) and shell variables apply only to that single invocation.
- `result.proc` exposes the underlying `subprocess.CompletedProcess` fields (`args`, `returncode`, `stdout`, `stderr`) inside a Pydantic `Result` model.
- Commands are executed through the system shell; validate or avoid untrusted input to prevent shell injection.

## License

Licensed under the [Apache-2.0 License](LICENSE). Copyright (c) conao3.
