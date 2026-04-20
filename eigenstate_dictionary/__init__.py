"""
eigenstate-dictionary — Prismatic Semantic Coordinate SDK

Maps English words to eigenstate coordinates E(w) = (theta, r, eta) in a
360° prismatic semantic space across 5 primary domains and 25 subcategories.

Quick start::

    from eigenstate_dictionary import map_word, map_batch, semantic_distance

    coord = map_word("ocean")
    print(coord["theta"], coord["domain"])

    dist = semantic_distance("love", "hate")
    print(dist["similarity"])
"""

from eigenstate_dictionary._calculator import (
    map_word,
    map_batch,
    combine_words,
    disambiguate,
    semantic_distance,
    calculate_eigenenergy,
    circular_mean,
    angular_distance,
    DOMAINS,
    SUBCATEGORIES,
    POLYSEMOUS,
    ALGORITHM_VER,
    R_REFLECTION,
    F_SQUARED,
)
from eigenstate_dictionary._validator import (
    validate_coordinate,
    validate_batch,
    audit_coverage,
    validate_polysemy_ordering,
    ValidationResult,
    DOMAIN_RANGES,
    SUBCATEGORY_RANGES,
    ALL_SUBCATEGORIES,
)
from eigenstate_dictionary._bias import (
    check_entry,
    audit_dataset,
    BiasCheckResult,
    DatasetBiasReport,
)
from eigenstate_dictionary.client import (
    EigenstateDictionaryClient,
    EigenstateDictionaryError,
    DEFAULT_API_URL,
)

__version__ = "1.0.0"

__all__ = [
    # calculator
    "map_word",
    "map_batch",
    "combine_words",
    "disambiguate",
    "semantic_distance",
    "calculate_eigenenergy",
    "circular_mean",
    "angular_distance",
    "DOMAINS",
    "SUBCATEGORIES",
    "POLYSEMOUS",
    "ALGORITHM_VER",
    "R_REFLECTION",
    "F_SQUARED",
    # validator
    "validate_coordinate",
    "validate_batch",
    "audit_coverage",
    "validate_polysemy_ordering",
    "ValidationResult",
    "DOMAIN_RANGES",
    "SUBCATEGORY_RANGES",
    "ALL_SUBCATEGORIES",
    # bias
    "check_entry",
    "audit_dataset",
    "BiasCheckResult",
    "DatasetBiasReport",
    # Tier 2 client
    "EigenstateDictionaryClient",
    "EigenstateDictionaryError",
    "DEFAULT_API_URL",
]
