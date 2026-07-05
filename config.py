"""Central configuration.

All tunables live here and are sourced from environment variables (with sane
defaults) so nothing operational is hard-coded across the codebase. Secrets are
read from the environment only — never stored in this file.
"""

import os

from dotenv import load_dotenv

# Load variables from a local .env file if present. Done once, here, so every
# module that imports `config` sees a fully-populated environment.
load_dotenv()

# --- LLM provider -----------------------------------------------------------
# Name of the environment variable that holds the provider API key. The key
# itself is never read into a module-level constant to avoid it leaking into
# logs, tracebacks or repr() output.
API_KEY_ENV_VAR = "OPENROUTER_API_KEY"

LLM_BASE_URL = os.environ.get("LLM_BASE_URL", "https://openrouter.ai/api/v1")
LLM_MODEL = os.environ.get("LLM_MODEL", "openrouter/free")

# --- Agent loop -------------------------------------------------------------
MAX_ITERATIONS = int(os.environ.get("AGENT_MAX_ITERATIONS", "20"))

# Directory the agent is allowed to read/write/execute within. Every file tool
# is sandboxed to this path.
WORKING_DIRECTORY = os.environ.get("AGENT_WORKING_DIRECTORY", "./calculator")

# --- File tools -------------------------------------------------------------
MAX_FILE_READ_CHARS = int(os.environ.get("MAX_FILE_READ_CHARS", "10000"))
PYTHON_EXEC_TIMEOUT_SECONDS = int(os.environ.get("PYTHON_EXEC_TIMEOUT_SECONDS", "30"))


def require_api_key() -> str:
    """Return the provider API key or raise a clear error if it is missing."""
    api_key = os.environ.get(API_KEY_ENV_VAR)
    if not api_key:
        raise RuntimeError(
            f"{API_KEY_ENV_VAR} environment variable not set. "
            f"Copy .env.example to .env and add your key."
        )
    return api_key
