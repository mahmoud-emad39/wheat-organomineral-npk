# Run every analysis in this repository, in order, from any directory.
import os
import subprocess
import sys

# 1. Work from the repository root so the relative paths resolve.
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# 2. Each script is also runnable on its own.
SCRIPTS = ["analysis.py", "maturity.py", "statistics.py", "phosphorus.py"]

for script in SCRIPTS:
    print(f"\n=== {script} ===")
    subprocess.run([sys.executable, script], check=True)

print("\nall four analyses finished")
