# AI Agent

A low-level, bare-bones test implementation of an AI coding agent.

A minimal, **sandboxed** CLI coding agent. Give it a task in natural language and
it plans a sequence of tool calls — listing files, reading them, writing them, and
running Python — to accomplish it, all confined to a single working directory.

This is a learning project (a toy version of agentic tools like Cursor or Claude
Code). **Do not point it at code you care about without committing first**, and be
deliberate about what you let an LLM read, write, and execute.

## Features

The agent has four tools, each restricted to the configured working directory:

| Tool                | Description                                    |
| ------------------- | ---------------------------------------------- |
| `get_files_info`    | List files with size and directory status      |
| `get_file_content`  | Read a file (truncated at a configurable limit)|
| `write_file`        | Create or overwrite a file                     |
| `run_python_file`   | Execute a Python file with optional arguments  |

## Security model

- **The working directory is a hard boundary.** Every tool resolves paths through
  `functions/sandbox.py`, which rejects any path (via `..` traversal or an absolute
  path) that escapes the working directory.
- **The working directory is injected by the caller, never by the model** — see
  `call_function.py`. The LLM cannot choose its own sandbox root.
- **Secrets stay in the environment.** The API key is read from `OPENROUTER_API_KEY`
  and never hard-coded or logged. `.env` is git-ignored; `.env.example` documents the
  required variables without leaking values.

## Setup

Requires Python 3.13+ and [uv](https://docs.astral.sh/uv/).

```bash
uv sync                    # install dependencies
cp .env.example .env       # then add your OPENROUTER_API_KEY
```

Get an API key at <https://openrouter.ai/keys>. Consider setting a spending limit
on the key.

## Usage

```bash
uv run main.py "your prompt here"

# See token usage and each tool call:
uv run main.py "fix the bug in the calculator" --verbose

# Point the agent at a different sandbox:
uv run main.py "list the files" --working-dir ./some/dir
```

## Configuration

All settings live in `config.py` and can be overridden via environment variables
(see `.env.example`): `LLM_BASE_URL`, `LLM_MODEL`, `AGENT_MAX_ITERATIONS`,
`AGENT_WORKING_DIRECTORY`, `MAX_FILE_READ_CHARS`, `PYTHON_EXEC_TIMEOUT_SECONDS`.

## Project layout

```
main.py              # CLI entrypoint + agent loop
config.py            # central configuration (env-driven)
call_function.py     # tool registry + dispatch
prompts.py           # system prompt
functions/
  sandbox.py         # shared path-sandboxing helper
  get_files_info.py
  get_file_content.py
  write_file.py
  run_python_file.py
calculator/          # sample project the agent operates on
test_*.py            # manual smoke-test scripts for the tools
```

## Testing the tools

The `test_*.py` scripts exercise each tool directly (no API key needed):

```bash
uv run test_get_files_info.py
uv run test_get_file_content.py
uv run test_write_file.py
uv run test_run_python_file.py
```
