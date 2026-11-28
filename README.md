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

Start the REPL:

```bash
pnai
```

Then enter any shell command at the prompt:

```
pnai> ls -la
pnai> echo "Hello, World!"
pnai> pwd
```

Exit with `Ctrl+C` or `Ctrl+D`.

## Requirements

- Python 3.11+
- Pydantic 2.3+

## License

Apache-2.0
