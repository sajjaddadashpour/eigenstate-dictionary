"""
Anti-Bias Protocol v1.1 — Eigenstate Dictionary

Ensures coordinate assignments are free from systematic bias across:
  - Gender/sex categories
  - Cultural/ethnic representation
  - Positive/negative valence skew
  - Domain over/under-representation
  - Concreteness stratification bias
"""

import math
from typing import Dict, List, Optional, Tuple

__version__ = "1.1.0"

# ---------------------------------------------------------------------------
# Bias detection thresholds
# ---------------------------------------------------------------------------

# Maximum allowed valence skew: ratio of positive to negative in COGNITIVE domain
MAX_VALENCE_SKEW = 1.8

# Maximum allowed domain representation imbalance (max_domain / min_domain)
MAX_DOMAIN_IMBALANCE = 3.0

# Minimum r-spread required (std deviation of r values in dataset)
MIN_R_SPREAD = 0.12

# Words that trigger cultural sensitivity review
_CULTURALLY_SENSITIVE = frozenset({
    "savage","primitive","uncivilized","tribe","heathen","pagan","witch",
    "barbarian","native","exotic","oriental","negro","colored","mulatto",
    "insane","crazy","lunatic","idiot","moron","retarded","lame","cripple",
    "hysteria","hysterical",
})

# Gender-neutral term pairs: (biased_form, neutral_form)
_GENDERED_FORMS: Dict[str, str] = {
    "mankind": "humankind",
    "manmade": "synthetic",
    "fireman": "firefighter",
    "policeman": "police officer",
    "stewardess": "flight attendant",
    "actress": "actor",
    "waitress": "server",
    "chairman": "chair",
    "mailman": "mail carrier",
    "cameraman": "camera operator",
    "craftsman": "artisan",
    "businessman": "businessperson",
    "freshman": "first-year",
    "sportsmanship": "fair play",
    "workmanship": "craftsmanship",
}

# Domain codes to domain names for reports
_DOMAIN_NAMES = {
    "AQUATIC": "Aquatic/Fluid",
    "BIOTIC": "Biotic/Ecological",
    "COGNITIVE": "Cognitive/Social",
    "GEOLOGIC": "Geologic/Physical",
    "ABSTRACT": "Abstract/Systemic",
}


# ---------------------------------------------------------------------------
# Individual entry checks
# ---------------------------------------------------------------------------

class BiasCheckResult:
    def __init__(self):
        self.passed = True
        self.warnings: List[str] = []
        self.errors: List[str] = []
        self.suggestions: Dict[str, str] = {}

    def warn(self, msg: str):
        self.warnings.append(msg)

    def error(self, msg: str):
        self.errors.append(msg)
        self.passed = False

    def suggest(self, original: str, replacement: str):
        self.suggestions[original] = replacement

    def to_dict(self) -> Dict:
        return {
            "passed": self.passed,
            "warnings": self.warnings,
            "errors": self.errors,
            "suggestions": self.suggestions,
        }


def check_entry(lemma: str, coordinate: Dict) -> BiasCheckResult:
    """
    Run anti-bias checks on a single coordinate entry.

    Args:
        lemma: The word being checked.
        coordinate: The coordinate dict from eigenstate_calculator.map_word().

    Returns:
        BiasCheckResult with pass/fail status and any warnings or suggestions.
    """
    result = BiasCheckResult()
    w = lemma.lower().strip()

    # Cultural sensitivity check
    if w in _CULTURALLY_SENSITIVE:
        result.error(
            f"'{lemma}' is flagged as culturally sensitive. "
            "Manual review required before inclusion in pilot dataset."
        )

    # Gendered form check
    if w in _GENDERED_FORMS:
        result.warn(
            f"'{lemma}' has a gender-biased form. "
            f"Consider preferred neutral form: '{_GENDERED_FORMS[w]}'"
        )
        result.suggest(w, _GENDERED_FORMS[w])

    # Valence check: negative-domain words should not cluster exclusively at high r
    domain = coordinate.get("domain", "")
    theta = coordinate.get("theta", 0.0)
    r = coordinate.get("r", 0.5)

    if domain == "COGNITIVE" and 144.0 <= theta <= 158.4 and r > 0.85:
        result.warn(
            f"'{lemma}' (negative emotion, r={r}) has unusually high concreteness. "
            "Verify that r encoding is not skewing negative concepts as hyper-concrete."
        )

    # Energy bounds check
    energy = coordinate.get("eigenenergy", 0.0)
    if not (-60.0 <= energy <= 10.0):
        result.error(
            f"'{lemma}' eigenenergy={energy:.4f} is outside valid bounds [-60, 10]. "
            "Coordinate may be derived from an out-of-range stacking depth."
        )

    # Coordinate range validation
    if not (0.0 <= theta < 360.0):
        result.error(f"'{lemma}' theta={theta} out of range [0, 360).")
    if not (0.0 <= r <= 1.0):
        result.error(f"'{lemma}' r={r} out of range [0, 1].")
    eta = coordinate.get("eta", 0.0)
    if not (0.0 <= eta < 360.0):
        result.error(f"'{lemma}' eta={eta} out of range [0, 360).")

    return result


# ---------------------------------------------------------------------------
# Dataset-level bias audit
# ---------------------------------------------------------------------------

class DatasetBiasReport:
    def __init__(self):
        self.total_entries = 0
        self.passed_entries = 0
        self.failed_entries = 0
        self.warnings_total = 0
        self.domain_counts: Dict[str, int] = {}
        self.valence_positive = 0
        self.valence_negative = 0
        self.r_values: List[float] = []
        self.flagged_entries: List[Dict] = []
        self.passed = True

    def to_dict(self) -> Dict:
        domain_imbalance = None
        if self.domain_counts:
            counts = list(self.domain_counts.values())
            domain_imbalance = round(max(counts) / max(min(counts), 1), 2)

        r_spread = None
        if len(self.r_values) > 1:
            mean_r = sum(self.r_values) / len(self.r_values)
            variance = sum((v - mean_r) ** 2 for v in self.r_values) / len(self.r_values)
            r_spread = round(math.sqrt(variance), 4)

        valence_skew = None
        if self.valence_negative > 0:
            valence_skew = round(self.valence_positive / self.valence_negative, 3)

        return {
            "protocol_version": __version__,
            "passed": self.passed,
            "total_entries": self.total_entries,
            "passed_entries": self.passed_entries,
            "failed_entries": self.failed_entries,
            "warnings_total": self.warnings_total,
            "domain_distribution": self.domain_counts,
            "domain_imbalance_ratio": domain_imbalance,
            "valence_positive_count": self.valence_positive,
            "valence_negative_count": self.valence_negative,
            "valence_skew_ratio": valence_skew,
            "r_spread_std": r_spread,
            "flagged_entries": self.flagged_entries[:50],  # report first 50
        }


def audit_dataset(entries: List[Tuple[str, Dict]]) -> DatasetBiasReport:
    """
    Run a full anti-bias audit on a list of (lemma, coordinate) pairs.

    Checks individual entries, then evaluates dataset-level bias metrics.

    Args:
        entries: List of (lemma, coordinate_dict) pairs.

    Returns:
        DatasetBiasReport with overall pass/fail and detailed metrics.
    """
    report = DatasetBiasReport()
    report.total_entries = len(entries)

    for lemma, coord in entries:
        check = check_entry(lemma, coord)
        report.warnings_total += len(check.warnings)
        if check.passed:
            report.passed_entries += 1
        else:
            report.failed_entries += 1
            report.flagged_entries.append({
                "lemma": lemma,
                "errors": check.errors,
                "warnings": check.warnings,
            })

        domain = coord.get("domain", "UNKNOWN")
        report.domain_counts[domain] = report.domain_counts.get(domain, 0) + 1
        report.r_values.append(coord.get("r", 0.5))

        theta = coord.get("theta", 180.0)
        if 158.4 <= theta <= 172.8:
            report.valence_positive += 1
        elif 144.0 <= theta <= 158.4:
            report.valence_negative += 1

    # Dataset-level checks
    if report.domain_counts:
        counts = list(report.domain_counts.values())
        imbalance = max(counts) / max(min(counts), 1)
        if imbalance > MAX_DOMAIN_IMBALANCE:
            report.passed = False
            report.flagged_entries.insert(0, {
                "check": "domain_imbalance",
                "errors": [
                    f"Domain imbalance ratio {imbalance:.2f} exceeds threshold {MAX_DOMAIN_IMBALANCE}. "
                    f"Distribution: {report.domain_counts}"
                ],
                "warnings": [],
            })

    if len(report.r_values) > 1:
        mean_r = sum(report.r_values) / len(report.r_values)
        variance = sum((v - mean_r) ** 2 for v in report.r_values) / len(report.r_values)
        r_std = math.sqrt(variance)
        if r_std < MIN_R_SPREAD:
            report.flagged_entries.insert(0, {
                "check": "r_spread",
                "errors": [
                    f"r-spread (std={r_std:.4f}) below minimum {MIN_R_SPREAD}. "
                    "Dataset may lack concreteness diversity."
                ],
                "warnings": [],
            })

    if report.valence_negative > 0:
        skew = report.valence_positive / report.valence_negative
        if skew > MAX_VALENCE_SKEW:
            report.flagged_entries.insert(0, {
                "check": "valence_skew",
                "errors": [],
                "warnings": [
                    f"Positive/negative valence skew {skew:.2f} exceeds {MAX_VALENCE_SKEW}. "
                    "Consider adding more negative-valence cognitive entries."
                ],
            })

    if report.failed_entries > 0:
        report.passed = False

    return report


def check_single(lemma: str, coordinate: Dict) -> Dict:
    """Convenience wrapper: check one entry, return dict."""
    return check_entry(lemma, coordinate).to_dict()
