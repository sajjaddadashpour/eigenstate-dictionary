# backward-compat shim — import from the installable package instead
from eigenstate_dictionary._bias import *  # noqa: F401, F403
from eigenstate_dictionary._bias import (  # noqa: F401
    check_entry, audit_dataset, BiasCheckResult, DatasetBiasReport, __version__,
)
