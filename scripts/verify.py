"""Run Peaches syntax, lint and native tests against this checkout."""
import os
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
subprocess.run([sys.executable, "-m", "pip", "install", "--no-build-isolation",
                "--no-deps", "."], cwd=root, check=True)
env = {**os.environ, "PYTHONPATH": str(root / "src")}
for args in [
    ("check", "src", "tests"),
    ("lint", "--profile", "wispsy-core-v1", "src", "tests"),
    ("test", "tests", "--backend", "unittest"),
]:
    subprocess.run([sys.executable, "-m", "peaches", *args], cwd=root, env=env, check=True)
