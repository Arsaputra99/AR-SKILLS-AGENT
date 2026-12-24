"""python -m ar_data_contract <schema_name> <file.json>"""
import sys

from .contracts import validate
from .validator import ContractError, load_json

if len(sys.argv) != 3:
    sys.exit(__doc__)
try:
    validate(sys.argv[1], load_json(sys.argv[2]))
except KeyError:
    sys.exit(f"unknown schema: {sys.argv[1]}")
except (ContractError, OSError) as exc:
    sys.exit(f"INVALID - {exc}")
print("VALID")
