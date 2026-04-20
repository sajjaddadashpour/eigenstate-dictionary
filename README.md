# Eigenstate Dictionary

**The world's first mathematical language system for AI concept exchange.**

Maps English words to precise eigenstate coordinates `E(w) = (θ, r, η)` in a 360°
prismatic semantic space — enabling AI systems to communicate with mathematical
precision about any human concept.

---

## What Is This?

Natural language is ambiguous. When an AI says "the bank overflowed," does it mean a
financial institution or a riverbank? When we say "light," do we mean illumination or
weight?

The Eigenstate Dictionary solves this by assigning every English word a precise
mathematical coordinate:

```
E(water) = (θ=64.8°, r=0.99, η=270°)  →  domain=AQUATIC, subcategory=A5 (Water-Boundary)
E(love)  = (θ=165.6°, r=0.75, η=0°)   →  domain=COGNITIVE, subcategory=C2 (Emotion-Positive)
E(logic) = (θ=309.6°, r=0.15, η=0°)   →  domain=ABSTRACT, subcategory=E2 (Logical-Philosophical)
```

Two AI systems that share this dictionary can exchange concepts with zero ambiguity.

## Coordinate Semantics

| Symbol | Name | Range | Meaning |
|--------|------|-------|---------|
| **θ** (theta) | Primary angle | [0°, 360°) | Domain family position |
| **r** | Radial magnitude | [0.0, 1.0] | Concreteness (0=abstract, 1=concrete) |
| **η** (eta) | Harmonic phase | {0°, 90°, 180°, 270°} | Semantic mode |

**Domains** (72° sectors):

| Domain | Range | Examples |
|--------|-------|---------|
| AQUATIC | 0° – 72° | ocean, river, cloud, wave |
| BIOTIC | 72° – 144° | tree, eagle, mushroom, grass |
| COGNITIVE | 144° – 216° | love, fear, thought, culture |
| GEOLOGIC | 216° – 288° | mountain, crystal, storm, desert |
| ABSTRACT | 288° – 360° | number, logic, time, system |

## Quickstart

```bash
git clone https://github.com/your-org/eigenstate-dictionary
cd eigenstate-dictionary
pip install -r requirements.txt
```

```python
from eigenstate_calculator import map_word, combine_words, disambiguate

# Map a word to coordinates
coord = map_word("water")
print(coord)
# {'lemma': 'water', 'theta': 64.8, 'r': 0.99, 'eta': 270.0,
#  'domain': 'AQUATIC', 'subcategory': 'A5', ...}

# Combine two concepts (weighted circular mean)
oasis = combine_words("desert", "water", weight_a=0.5)
print(f"oasis → θ={oasis['theta']:.1f}° ({oasis['domain']})")

# Disambiguate polysemous words using context
bank = disambiguate("bank", context=["river", "flood", "water"])
print(f"bank (river context) → sense='{bank['sense_key']}' θ={bank['theta']}°")
```

## Contents

```
eigenstate-dictionary/
  eigenstate_calculator.py      Phase 1 E(n,T) engine — deterministic coordinate derivation
  anti_bias_protocol.py         v1.1 compliance checker — bias detection and auditing
  coordinate_validator.py       QA validation rules — 8 validation checks
  generate_pilot_dataset.py     Regenerate the pilot dataset from scratch
  pilot_dataset/
    coordinates_25k.csv         24,996 certified entries (lemma, theta, r, eta, domain, subcategory)
    coordinates_25k.json        Same data in JSON format
    README.md                   Field specification and usage examples
  examples/
    basic_lookup.py             Single and batch word lookup with semantic distance
    word_combination.py         Hybrid concept computation (oasis, steam, empathy...)
    context_disambiguation.py   Polysemy resolution with context words
    jupyter_walkthrough.ipynb   Full interactive walkthrough with visualizations
  docs/
    mathematical_specification.md   Full E(n,T) math spec, coordinate derivation
    subcategory_matrix.md           All 25 subcategories with ranges and examples
    anti_bias_protocol.md           v1.1 bias protocol specification
  tests/
    test_calculator.py          Unit + integration tests (pytest)
  .github/workflows/ci.yml      CI: tests, dataset QA, anti-bias audit, lint
  LICENSE                       MIT
  requirements.txt
```

## Pilot Dataset

The `pilot_dataset/` directory contains **24,996 certified entries** from the first
phase of the full Oxford Dictionary expansion (170,000+ entries planned).

Each entry has been:
- Computed by the Phase 1 `eigenstate_calculator.py` engine (v1.0.0)
- Validated against all 8 QA rules in `coordinate_validator.py`
- Audited by `anti_bias_protocol.py` v1.1

### Load the dataset

```python
import csv

with open("pilot_dataset/coordinates_25k.csv") as f:
    entries = {row["lemma"]: row for row in csv.DictReader(f)}

print(entries["desert"])
# {'lemma': 'desert', 'theta': '225.0', 'r': '0.8', 'eta': '0.0',
#  'domain': 'GEOLOGIC', 'subcategory': 'D1'}
```

## Key Features

### Hybrid Concept Computation

```python
from eigenstate_calculator import combine_words

# Oasis = desert ∩ water (equal weights)
result = combine_words("desert", "water", weight_a=0.5)

# Head-modifier compound (dominant component = 0.65)
result = combine_words("water", "color", weight_a=0.65)
```

The algorithm uses **weighted circular mean** for θ, correctly handling
the wrap-around at 0°/360° that linear averaging fails on.

### Polysemy Resolution

```python
from eigenstate_calculator import disambiguate

# "tree" has 4 senses: botanical, data-structure, genealogy, decision-tree
botanical = disambiguate("tree", context=["forest", "leaf", "bark"])
print(botanical["sense_key"])   # → "tree_botanical"

computer  = disambiguate("tree", context=["graph", "node", "algorithm"])
print(computer["sense_key"])    # → "tree_data"
```

### Semantic Distance

```python
from eigenstate_calculator import semantic_distance

d = semantic_distance("ocean", "desert")
print(d["angular_distance"])   # degrees apart
print(d["similarity"])         # 0.0–1.0
print(d["same_domain"])        # False
```

### QA Validation

```python
from coordinate_validator import validate_coordinate, audit_coverage

# Validate a single coordinate
result = validate_coordinate("love", map_word("love"))
print(result.valid, result.errors)

# Check all 25 subcategories are represented
coverage = audit_coverage(entries)
print(coverage["coverage_percent"])   # e.g. 100.0
```

## Regenerating the Dataset

```bash
python generate_pilot_dataset.py
```

Writes `pilot_dataset/coordinates_25k.csv` and `coordinates_25k.json`.
Output is fully deterministic (same algorithm version → same output).

## Running Tests

```bash
pytest tests/ -v
```

CI also validates the pilot dataset QA pass rate (≥95%) and anti-bias audit.

## Mathematical Foundation

The coordinate system is built on the `E(n,T)` eigenenergy function:

```
E(n, T) = 0.5·(T/n)² + R·(1 − cos T) + F²·(1/n²)·δ(n,1)

Where:
  n   = stacking depth (word complexity, 1.0–5.0+)
  T   = theta in radians
  R   = reflectance constant (0.98889694)
  F²  = interference coefficient (−39.84)
  δ   = Kronecker delta
```

Full specification: [docs/mathematical_specification.md](docs/mathematical_specification.md)

## Roadmap

- [ ] 25,000 entries (this release — Phase 1 pilot)
- [ ] 50,000 entries (Phase 6 Month 2)
- [ ] 100,000 entries (Phase 6 Month 3)
- [ ] 170,000+ entries (full Oxford Dictionary — Phase 6 complete)
- [ ] Multilingual extensions (Phase 7)
- [ ] REST API with vector similarity search
- [ ] Embedding integration (export to numpy/torch tensors)

## License

MIT — see [LICENSE](LICENSE).

## Citation

```bibtex
@software{eigenstate_dictionary_2026,
  title  = {Eigenstate Dictionary: Mathematical Coordinates for English Language Concepts},
  year   = {2026},
  url    = {https://github.com/your-org/eigenstate-dictionary},
  note   = {Phase 1 pilot dataset, 24,996 entries, algorithm v1.0.0}
}
```
