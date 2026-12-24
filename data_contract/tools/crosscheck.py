import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ar_data_contract import Registry
from tests.cases import mutations, positives

reg = Registry()
cases = [(n, d) for n, d in positives()] + [(n, d) for _, n, d in mutations()]
payload = [[n, d, not reg.errors(n, d)] for n, d in cases]
sys.exit(subprocess.run(["node", str(Path(__file__).with_name("ajv_crosscheck.js"))],
                        input=json.dumps(payload), text=True).returncode)
