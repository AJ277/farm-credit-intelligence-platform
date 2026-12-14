"""Restricted execution boundary for dashboard and report data retrieval."""

import json
import subprocess
from pathlib import Path

# Re-export errors so callers can handle execution failures without importing subprocess.
CalledProcessError = subprocess.CalledProcessError
TimeoutExpired = subprocess.TimeoutExpired

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / "scripts" / "platform.sh"

ALLOWED_COMMANDS = frozenset({
    ("finance", "--limit", "5"),
    ("documents", "Farm Credit System funding conditions", "--mode", "lexical"),
})


def get_data(*arguments):
    """Execute only approved read-only queries; reject everything else."""
    if any(not isinstance(arg, str) for arg in arguments) or arguments not in ALLOWED_COMMANDS:
        raise ValueError("Unauthorized platform command arguments")

    result = subprocess.run(
        [str(LAUNCHER), *arguments],
        cwd=ROOT,
        shell=False,
        capture_output=True,
        text=True,
        check=True,
        timeout=120,
    )
    return json.loads(result.stdout)
