"""Run the 20 standalone examples, reporting failures without network access."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
env = dict(os.environ, MPLBACKEND="Agg")
failed = []
with tempfile.TemporaryDirectory() as tmp:
    for i in range(1, 21):
        path = root / "examples" / ("chapter_%02d.py" % i)
        run = subprocess.run([sys.executable, str(path)], cwd=tmp, env=env,
                             capture_output=True, text=True, timeout=90)
        if run.returncode:
            failed.append(i)
            print("FAIL", i, run.stderr[-2000:])
        else:
            print("PASS chapter %02d" % i)
if failed:
    sys.exit("Failed chapters: " + ", ".join(map(str, failed)))
print("All 20 examples ran successfully.")
