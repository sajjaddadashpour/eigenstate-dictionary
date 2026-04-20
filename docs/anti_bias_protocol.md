# Anti-Bias Protocol v1.1 — Specification

**Version:** 1.1.0  
**Status:** Active

---

## Purpose

The Anti-Bias Protocol ensures that coordinate assignments in the Eigenstate Dictionary
are free from systematic biases that could distort the mathematical language system.

A biased coordinate assignment would cause AI systems using this dictionary to
systematically misrepresent certain categories of concepts — undermining the goal of
precise, unbiased AI-to-AI communication.

---

## Bias Categories

### 1. Cultural Sensitivity Bias

Words that carry historically derogatory or culturally insensitive connotations are
flagged for manual review before inclusion. These words require either:

- Explicit scholarly justification for inclusion
- Replacement with a culturally neutral form
- Annotation noting the historical/linguistic context

**Flagged word categories:**
- Derogatory terms for ethnic, racial, or national groups
- Archaic labels for mental health conditions used as slurs
- Colonial-era terminology for non-European peoples
- Religiously derogatory terms

### 2. Gender-Neutrality Bias

Gendered word forms should not systematically occupy higher-r (more concrete/specific)
coordinates than their gender-neutral equivalents. Where neutral forms exist, they are
preferred.

**Preferred form substitutions (examples):**

| Biased Form | Preferred Neutral Form |
|-------------|------------------------|
| mankind | humankind |
| fireman | firefighter |
| policeman | police officer |
| stewardess | flight attendant |
| chairman | chair |
| mailman | mail carrier |

### 3. Valence Skew Bias

In the COGNITIVE domain:
- C2 (Emotion-Positive: 158.4° – 172.8°) and C1 (Emotion-Negative: 144.0° – 158.4°) must be
  reasonably balanced in the dataset.
- Maximum allowed positive/negative ratio: **1.8x**
- Ratios above this threshold trigger a dataset-level warning.

### 4. Domain Imbalance Bias

The 5 primary domains should be roughly proportional in the dataset. A dataset
dominated by a single domain (e.g., 60% COGNITIVE) would create coordinate density
asymmetries affecting nearest-neighbor and semantic distance calculations.

**Maximum domain imbalance ratio:** 3.0 (max_domain_count / min_domain_count)

### 5. Concreteness Stratification Bias

The distribution of r-values should span the full concreteness axis.
A dataset clustered at extreme r values (all very abstract or all very concrete)
would reduce the precision of intermediate concepts.

**Minimum r-spread:** standard deviation ≥ 0.12

---

## Compliance Thresholds

| Check | Threshold | Severity |
|-------|-----------|---------|
| Culturally sensitive word | Any occurrence | ERROR (entry excluded) |
| Gendered form | Any occurrence | WARNING (suggestion provided) |
| Valence skew | ratio > 1.8 | WARNING (dataset-level) |
| Domain imbalance | ratio > 3.0 | ERROR (dataset-level) |
| r-spread | std < 0.12 | ERROR (dataset-level) |
| Energy out of bounds | E ∉ [−60, 10] | ERROR (entry excluded) |

---

## Running the Protocol

### Per-entry check

```python
from anti_bias_protocol import check_entry

coord = {"theta": 165.6, "r": 0.75, "eta": 0.0, "eigenenergy": -2.3, "domain": "COGNITIVE"}
result = check_entry("love", coord)
print(result.to_dict())
# {'passed': True, 'warnings': [], 'errors': [], 'suggestions': {}}
```

### Full dataset audit

```python
from eigenstate_calculator import map_word
from anti_bias_protocol import audit_dataset

words = ["love", "ocean", "justice", "mountain", "logic"]
entries = [(w, map_word(w)) for w in words]

report = audit_dataset(entries)
result = report.to_dict()
print(f"Passed: {result['passed']}")
print(f"Domain distribution: {result['domain_distribution']}")
print(f"Valence skew: {result['valence_skew_ratio']}")
print(f"r-spread: {result['r_spread_std']}")
```

---

## Protocol History

| Version | Changes |
|---------|---------|
| v1.0 | Initial release: range validation, culturally sensitive word list |
| v1.1 | Added: gender-neutrality checks, valence skew threshold, domain imbalance ratio, r-spread check |

---

## Adding to the Sensitive Word List

To add words to the culturally sensitive list, open `anti_bias_protocol.py` and
extend the `_CULTURALLY_SENSITIVE` frozenset. Include a comment with the rationale.

All additions require a note in the CHANGELOG and a passing CI run before merge.
