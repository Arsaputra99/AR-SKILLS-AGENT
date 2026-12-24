"""AR SKILLS PROJECT - Data Contract (ZIP 02)."""
from .validator import ContractError, Registry, load_json
from .contracts import (build_input, check_consistency, make_error, validate,
                        validate_input, validate_output, validate_message, SKILLS, DEPENDS_ON)
__version__ = "1.0.0"
