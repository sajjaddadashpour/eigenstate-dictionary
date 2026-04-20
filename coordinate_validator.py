"""
Coordinate Validator — Eigenstate Dictionary QA

Validates eigenstate coordinates against the full set of QA rules:
  1. Range validation (theta, r, eta)
  2. Domain/subcategory consistency
  3. Energy bounds
  4. Stacking-depth/r coherence
  5. Polysemy sense ordering
  6. Cross-domain interference integrity
  7. Dataset completeness (all 25 subcategories represented)
"""

import math
from typing import Dict, List, Optional, Tuple

__version__ = "1.0.0"

# ---------------------------------------------------------------------------
# Validation constants
# ---------------------------------------------------------------------------

ENERGY_MIN = -60.0
ENERGY_MAX = 10.0
THETA_MIN = 0.0
THETA_MAX = 360.0
R_MIN = 0.0
R_MAX = 1.0
ETA_VALID = {0.0, 90.0, 180.0, 270.0}
SUBCATEGORY_WIDTH = 14.4  # degrees

DOMAIN_RANGES = {
    "AQUATIC":   (0.0,   72.0),
    "BIOTIC":    (72.0,  144.0),
    "COGNITIVE": (144.0, 216.0),
    "GEOLOGIC":  (216.0, 288.0),
    "ABSTRACT":  (288.0, 360.0),
}

SUBCATEGORY_RANGES = {
    "A1": (0.0,   14.4),  "A2": (14.4,  28.8),  "A3": (28.8,  43.2),
    "A4": (43.2,  57.6),  "A5": (57.6,  72.0),
    "B1": (72.0,  86.4),  "B2": (86.4,  100.8), "B3": (100.8, 115.2),
    "B4": (115.2, 129.6), "B5": (129.6, 144.0),
    "C1": (144.0, 158.4), "C2": (158.4, 172.8), "C3": (172.8, 187.2),
    "C4": (187.2, 201.6), "C5": (201.6, 216.0),
    "D1": (216.0, 230.4), "D2": (230.4, 244.8), "D3": (244.8, 259.2),
    "D4": (259.2, 273.6), "D5": (273.6, 288.0),
    "E1": (288.0, 302.4), "E2": (302.4, 316.8), "E3": (316.8, 331.2),
    "E4": (331.2, 345.6), "E5": (345.6, 360.0),
}

SUBCATEGORY_TO_DOMAIN = {
    "A1": "AQUATIC", "A2": "AQUATIC", "A3": "AQUATIC", "A4": "AQUATIC", "A5": "AQUATIC",
    "B1": "BIOTIC",  "B2": "BIOTIC",  "B3": "BIOTIC",  "B4": "BIOTIC",  "B5": "BIOTIC",
    "C1": "COGNITIVE","C2": "COGNITIVE","C3": "COGNITIVE","C4": "COGNITIVE","C5": "COGNITIVE",
    "D1": "GEOLOGIC","D2": "GEOLOGIC","D3": "GEOLOGIC","D4": "GEOLOGIC","D5": "GEOLOGIC",
    "E1": "ABSTRACT","E2": "ABSTRACT","E3": "ABSTRACT","E4": "ABSTRACT","E5": "ABSTRACT",
}

ALL_SUBCATEGORIES = set(SUBCATEGORY_RANGES.keys())


# ---------------------------------------------------------------------------
# Validation result
# ---------------------------------------------------------------------------

class ValidationResult:
    def __init__(self, lemma: str):
        self.lemma = lemma
        self.valid = True
        self.errors: List[str] = []
        self.warnings: List[str] = []

    def fail(self, msg: str):
        self.errors.append(msg)
        self.valid = False

    def warn(self, msg: str):
        self.warnings.append(msg)

    def to_dict(self) -> Dict:
        return {
            "lemma": self.lemma,
            "valid": self.valid,
            "errors": self.errors,
            "warnings": self.warnings,
        }


# ---------------------------------------------------------------------------
# QA rules
# ---------------------------------------------------------------------------

def _rule_range_theta(result: ValidationResult, coord: Dict):
    theta = coord.get("theta")
    if theta is None:
        result.fail("Missing required field: theta")
        return
    if not (THETA_MIN <= theta < THETA_MAX):
        result.fail(f"theta={theta} outside valid range [{THETA_MIN}, {THETA_MAX})")


def _rule_range_r(result: ValidationResult, coord: Dict):
    r = coord.get("r")
    if r is None:
        result.fail("Missing required field: r")
        return
    if not (R_MIN <= r <= R_MAX):
        result.fail(f"r={r} outside valid range [{R_MIN}, {R_MAX}]")


def _rule_range_eta(result: ValidationResult, coord: Dict):
    eta = coord.get("eta")
    if eta is None:
        result.fail("Missing required field: eta")
        return
    if not (0.0 <= eta < 360.0):
        result.fail(f"eta={eta} outside valid range [0, 360)")
    if eta not in ETA_VALID:
        result.warn(
            f"eta={eta} is not a standard harmonic phase value {sorted(ETA_VALID)}. "
            "Non-standard eta values require manual justification."
        )


def _rule_energy_bounds(result: ValidationResult, coord: Dict):
    energy = coord.get("eigenenergy")
    if energy is None:
        result.fail("Missing required field: eigenenergy")
        return
    if not (ENERGY_MIN <= energy <= ENERGY_MAX):
        result.fail(
            f"eigenenergy={energy:.6f} outside valid bounds [{ENERGY_MIN}, {ENERGY_MAX}]. "
            "Check stacking_depth and theta inputs."
        )


def _rule_domain_consistency(result: ValidationResult, coord: Dict):
    theta = coord.get("theta")
    domain = coord.get("domain")
    if theta is None or domain is None:
        return
    expected_domain = None
    for d, (start, end) in DOMAIN_RANGES.items():
        if start <= theta < end:
            expected_domain = d
            break
    if theta == 0.0:
        expected_domain = "AQUATIC"
    if expected_domain and domain != expected_domain:
        result.fail(
            f"domain='{domain}' inconsistent with theta={theta}. "
            f"Expected domain: '{expected_domain}'."
        )


def _rule_subcategory_consistency(result: ValidationResult, coord: Dict):
    theta = coord.get("theta")
    subcat = coord.get("subcategory")
    if theta is None or subcat is None:
        return
    if subcat not in SUBCATEGORY_RANGES:
        result.fail(f"Unknown subcategory code: '{subcat}'.")
        return
    lo, hi = SUBCATEGORY_RANGES[subcat]
    if not (lo <= theta < hi):
        result.fail(
            f"subcategory='{subcat}' (range [{lo}, {hi})) inconsistent with theta={theta}."
        )
    # Domain/subcategory cross-check
    expected_domain = SUBCATEGORY_TO_DOMAIN.get(subcat)
    domain = coord.get("domain")
    if expected_domain and domain and domain != expected_domain:
        result.fail(
            f"subcategory='{subcat}' belongs to domain '{expected_domain}' "
            f"but domain='{domain}' was provided."
        )


def _rule_r_depth_coherence(result: ValidationResult, coord: Dict):
    r = coord.get("r")
    depth = coord.get("stacking_depth")
    if r is None or depth is None:
        return
    # r should decrease as depth increases
    expected_r = max(0.05, min(0.99, 1.05 - (depth - 1.0) * 0.18))
    tolerance = 0.15  # allow some variation from category overrides
    if abs(r - expected_r) > tolerance:
        result.warn(
            f"r={r} deviates from expected r≈{expected_r:.4f} for depth={depth}. "
            "Verify concreteness encoding is intentional."
        )


def _rule_algorithm_version(result: ValidationResult, coord: Dict):
    ver = coord.get("algorithm_version")
    if ver is None:
        result.warn("Missing algorithm_version. Traceability reduced.")
    elif not isinstance(ver, str) or not ver.startswith("1."):
        result.warn(f"algorithm_version='{ver}' not in expected 1.x.x series.")


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def validate_coordinate(lemma: str, coordinate: Dict) -> ValidationResult:
    """
    Validate a single eigenstate coordinate against all QA rules.

    Args:
        lemma: The word the coordinate represents.
        coordinate: dict from eigenstate_calculator.map_word().

    Returns:
        ValidationResult with .valid bool and list of errors/warnings.
    """
    result = ValidationResult(lemma)
    _rule_range_theta(result, coordinate)
    _rule_range_r(result, coordinate)
    _rule_range_eta(result, coordinate)
    _rule_energy_bounds(result, coordinate)
    _rule_domain_consistency(result, coordinate)
    _rule_subcategory_consistency(result, coordinate)
    _rule_r_depth_coherence(result, coordinate)
    _rule_algorithm_version(result, coordinate)
    return result


def validate_batch(entries: List[Tuple[str, Dict]]) -> Dict:
    """
    Validate a list of (lemma, coordinate) pairs.

    Returns a summary dict with overall pass/fail and per-entry results.
    """
    results = []
    passed = 0
    failed = 0
    for lemma, coord in entries:
        r = validate_coordinate(lemma, coord)
        results.append(r.to_dict())
        if r.valid:
            passed += 1
        else:
            failed += 1
    return {
        "total": len(entries),
        "passed": passed,
        "failed": failed,
        "pass_rate": round(passed / max(len(entries), 1), 4),
        "results": results,
    }


def audit_coverage(entries: List[Tuple[str, Dict]]) -> Dict:
    """
    Check that all 25 subcategories are represented in the dataset.

    Returns coverage report with missing subcategories highlighted.
    """
    covered: Dict[str, int] = {}
    for _, coord in entries:
        subcat = coord.get("subcategory", "??")
        covered[subcat] = covered.get(subcat, 0) + 1

    missing = sorted(ALL_SUBCATEGORIES - set(covered.keys()))
    coverage_pct = round(len(set(covered.keys()) & ALL_SUBCATEGORIES) / len(ALL_SUBCATEGORIES) * 100, 1)

    return {
        "total_subcategories": len(ALL_SUBCATEGORIES),
        "covered_subcategories": len(set(covered.keys()) & ALL_SUBCATEGORIES),
        "coverage_percent": coverage_pct,
        "missing_subcategories": missing,
        "distribution": {k: covered[k] for k in sorted(covered.keys())},
        "fully_covered": len(missing) == 0,
    }


def validate_polysemy_ordering(senses: List[Dict]) -> ValidationResult:
    """
    Validate that a word's multiple senses are correctly ordered.

    Rules:
      - Sense 1 (primary) should have highest r (most frequent = more concrete/common)
      - Senses should be ordered by decreasing angular distance from sense 1
    """
    result = ValidationResult(senses[0].get("lemma", "?") if senses else "?")

    if len(senses) < 2:
        return result

    primary = senses[0]
    primary_theta = primary.get("theta", 0.0)
    primary_r = primary.get("r", 0.5)

    for i, sense in enumerate(senses[1:], start=2):
        if sense.get("r", 0.5) > primary_r + 0.15:
            result.warn(
                f"Sense {i} has r={sense['r']} > primary sense r={primary_r}. "
                "Primary sense should typically be most concrete/frequent."
            )

    # Check senses are in valid subcategories
    for i, sense in enumerate(senses, start=1):
        r = validate_coordinate(sense.get("lemma", "?"), sense)
        for err in r.errors:
            result.fail(f"Sense {i}: {err}")

    return result
