# backward-compat shim — import from the installable package instead
from eigenstate_dictionary._validator import *  # noqa: F401, F403
from eigenstate_dictionary._validator import (  # noqa: F401
    validate_coordinate, validate_batch, audit_coverage, validate_polysemy_ordering,
    ValidationResult, DOMAIN_RANGES, SUBCATEGORY_RANGES, ALL_SUBCATEGORIES, __version__,
)
