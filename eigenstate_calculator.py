# backward-compat shim — import from the installable package instead
from eigenstate_dictionary._calculator import *  # noqa: F401, F403
from eigenstate_dictionary._calculator import (  # noqa: F401
    map_word, map_batch, combine_words, disambiguate, semantic_distance,
    calculate_eigenenergy, circular_mean, angular_distance,
    DOMAINS, SUBCATEGORIES, POLYSEMOUS, ALGORITHM_VER,
    R_REFLECTION, F_SQUARED, __version__,
)
