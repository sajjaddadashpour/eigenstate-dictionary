# Mathematical Specification — Eigenstate Coordinate System

**Version:** 1.0.0  
**Engine:** Phase 1 (certified)

---

## 1. Coordinate Tuple

Every English word `w` receives a coordinate assignment in the Eigenstate Language Space (ELS):

```
E(w) = (θ, r, η)
```

| Symbol | Name | Domain | Semantics |
|--------|------|--------|-----------|
| θ (theta) | Primary angle | [0°, 360°) | Domain family membership |
| r | Radial magnitude | [0.0, 1.0] | Conceptual concreteness / specificity |
| η (eta) | Harmonic phase | {0°, 90°, 180°, 270°} | Semantic nuance within subcategory |

**Extended form for polysemous words:**
```
E(w, n) = (θₙ, rₙ, ηₙ)   where n ∈ {1, 2, ..., 9} is the sense index
```

---

## 2. E(n,T) Energy Function

The eigenenergy scalar `E(n,T)` provides a single-value semantic "energy" for ranking
and validation:

```
E(n, T) = 0.5·(T/n)² + R·(1 − cos T) + F²·(1/n²)·δ(n,1)
```

Where:
- `n` = stacking depth (derived from word complexity, see §5)
- `T` = θ in radians
- `R` = reflectance constant = 0.98889694
- `F²` = interference coefficient = −39.84
- `δ(n,1)` = Kronecker delta: 1 if n=1, else 0

**Valid energy range:** `E ∈ [−60.0, 10.0]`

Entries outside this range fail QA validation and are excluded from the dataset.

---

## 3. Semantic Space Geometry

### 3.1 Pentagon Domain Structure

The 360° circle is divided into 5 primary domains, each spanning 72°:

```
      0° / 360°
         │  AQUATIC (0°–72°)
    ABSTRACT        BIOTIC
  (288°–360°)    (72°–144°)
    
  GEOLOGIC        COGNITIVE
  (216°–288°)  (144°–216°)
         │
        216°
```

| Domain | Range | Description |
|--------|-------|-------------|
| AQUATIC | 0° – 72° | Water, fluid dynamics, marine, atmospheric water |
| BIOTIC | 72° – 144° | Flora, fauna, biology, ecology |
| COGNITIVE | 144° – 216° | Emotions, thought, culture, social, language |
| GEOLOGIC | 216° – 288° | Earth, minerals, terrain, climate, atmosphere |
| ABSTRACT | 288° – 360° | Mathematics, logic, time, constructed systems |

### 3.2 Radial Magnitude (r) Scale

```
r = 0.0  → maximally abstract (e.g., "existence", "infinity", "null")
r = 0.1  → highly abstract (e.g., "logic", "time", "meaning")
r = 0.3  → abstract concept (e.g., "justice", "culture", "democracy")
r = 0.5  → intermediate (e.g., "climate", "language", "society")
r = 0.7  → concrete general (e.g., "tree", "water", "mountain")
r = 0.9  → concrete specific (e.g., "oak", "saltwater", "granite")
r = 1.0  → maximally concrete / proper noun / unique referent
```

**Derivation:** `r = max(0.05, min(0.99, 1.05 − (n − 1.0) × 0.18))`

where `n` is the stacking depth (see §5).

### 3.3 Harmonic Phase (η) Values

η encodes semantic mode within a subcategory:

| η | Mode | Description | Examples |
|---|------|-------------|---------|
| 0° | Prototypical | Default/central instance | "water", "tree", "number" |
| 90° | Process/Action | Dynamic, transformative | "flowing", "growing", "calculating" |
| 180° | Negation/Absence | Void, opposition | "void", "silence", "dark" |
| 270° | Collective/System | Aggregate, systemic | "forest", "ocean", "mathematics" |

---

## 4. Domain Classification Matrix

### 4.1 25-Subcategory Structure

Each domain is divided into 5 subcategories (72° ÷ 5 = 14.4° each):

**AQUATIC (0° – 72°)**

| Code | Name | Range | Anchor | Examples |
|------|------|-------|--------|---------|
| A1 | Marine-Oceanic | 0.0° – 14.4° | 7.2° | ocean, coral, tide, whale |
| A2 | Freshwater | 14.4° – 28.8° | 21.6° | river, lake, stream, rain |
| A3 | Atmospheric-Water | 28.8° – 43.2° | 36.0° | cloud, fog, mist, dew |
| A4 | Fluid-Dynamic | 43.2° – 57.6° | 50.4° | flow, current, vortex, wave |
| A5 | Water-Boundary | 57.6° – 72.0° | 64.8° | marsh, wetland, water (canonical) |

**BIOTIC (72° – 144°)**

| Code | Name | Range | Anchor | Examples |
|------|------|-------|--------|---------|
| B1 | Flora-Aquatic | 72.0° – 86.4° | 79.2° | algae, seaweed, reed |
| B2 | Flora-Ground | 86.4° – 100.8° | 93.6° | grass, herb, shrub, fern |
| B3 | Flora-Arboreal | 100.8° – 115.2° | 108.0° | tree (botanical), forest, trunk |
| B4 | Fauna-Invertebrate | 115.2° – 129.6° | 122.4° | insect, worm, mollusk |
| B5 | Fauna-Vertebrate | 129.6° – 144.0° | 136.8° | mammal, bird, fish |

**COGNITIVE (144° – 216°)**

| Code | Name | Range | Anchor | Examples |
|------|------|-------|--------|---------|
| C1 | Emotion-Negative | 144.0° – 158.4° | 151.2° | fear, grief, despair |
| C2 | Emotion-Positive | 158.4° – 172.8° | 165.6° | joy, love, hope |
| C3 | Cognitive-Process | 172.8° – 187.2° | 180.0° | thought, belief, memory |
| C4 | Social-Relational | 187.2° – 201.6° | 194.4° | family, friendship, society |
| C5 | Cultural-Symbolic | 201.6° – 216.0° | 208.8° | art, language, ritual |

**GEOLOGIC (216° – 288°)**

| Code | Name | Range | Anchor | Examples |
|------|------|-------|--------|---------|
| D1 | Arid-Desert | 216.0° – 230.4° | 223.2° | desert (canonical at 225°), dune |
| D2 | Rocky-Mountain | 230.4° – 244.8° | 237.6° | mountain, cliff, cave, rock |
| D3 | Soil-Sediment | 244.8° – 259.2° | 252.0° | soil, clay, sand, sediment |
| D4 | Mineral-Crystalline | 259.2° – 273.6° | 266.4° | crystal, ore, gem, metal |
| D5 | Atmospheric-Dry | 273.6° – 288.0° | 280.8° | wind, storm, heat, cold |

**ABSTRACT (288° – 360°)**

| Code | Name | Range | Anchor | Examples |
|------|------|-------|--------|---------|
| E1 | Mathematical | 288.0° – 302.4° | 295.2° | number, equation, set, proof |
| E2 | Logical-Philosophical | 302.4° – 316.8° | 309.6° | truth, logic, category, being |
| E3 | Temporal-Process | 316.8° – 331.2° | 324.0° | time, change, sequence, cause |
| E4 | Constructed-Physical | 331.2° – 345.6° | 338.4° | building, machine, tool, bridge |
| E5 | Constructed-Abstract | 345.6° – 360.0° | 352.8° | law, system, protocol, language |

### 4.2 Confirmed Anchor Points

These canonical assignments anchor the classification system:

| Word | θ | Subcategory | Justification |
|------|---|-------------|---------------|
| water | 64.8° | A5 | AQUATIC/BIOTIC boundary — water as life-enabling |
| desert | 225.0° | D1 | Canonical arid terrain anchor |
| love | 165.6° | C2 | Canonical positive emotion anchor |
| death | 180.0° | C3 | COGNITIVE center — most fundamental cognitive concept |
| zero | 0.0° | A1/E1 boundary | Ground state — mathematical null |

---

## 5. Stacking Depth Derivation

Stacking depth `n` encodes word complexity/derivation level:

| Depth | Category | Examples |
|-------|----------|---------|
| 1.0 | Primitive (≤3 chars, primordial) | "sea", "god", "war", "fire" |
| 2.1 | Core emotional/flow | "love", "fear", "water", "blood" |
| 2.5 | Common monosyllabic | "tree", "rock", "form" |
| 3.0 | Bisyllabic words | "river", "forest", "anger" |
| 3.8 | Trisyllabic | "crystal", "justice", "culture" |
| 4.2 | Quadrisyllabic | "philosophy", "democracy" |
| 5.0+ | Highly derived | "institutionalization", "photosynthesis" |

A deterministic hash offset (±0–0.3) is added for uniqueness within depth bands.

---

## 6. Cross-Domain Interference (Hybrid Concepts)

For concepts at the intersection of multiple domains:

```
θ_hybrid = atan2(Σ(wᵢ·sin(θᵢ)), Σ(wᵢ·cos(θᵢ)))
```

This weighted circular mean correctly captures semantic midpoints. Example:

**Oasis** = desert ∩ water:
```
θ_desert = 225°, w = 1.0   →  sin = −0.7071, cos = −0.7071
θ_water  =  72°, w = 1.0   →  sin = +0.9511, cos = +0.3090

sin_sum = 0.2440
cos_sum = −0.3981

θ_oasis = atan2(0.2440, −0.3981) = 148.5°  [COGNITIVE: refuge/survival]
```

The result falls in the COGNITIVE domain (C1/C2 boundary) — correctly capturing
that an oasis's primary meaning is its emotional/survival significance.

---

## 7. Polysemy and Sense Indexing

Words with multiple distinct senses receive indexed coordinates:

**Display notation:** `word₁`, `word₂`, `word₃`  
**API notation:** `{"lemma": "word", "sense": 1}`

**Assignment rules:**
1. Sense 1 = most frequent/prototypical usage
2. Senses 2+ ordered by semantic distance from sense 1 (closest first)
3. Maximum 9 senses per lemma

**Tree example:**
```
tree₁ (B3, θ=108.0°, r=0.7)  → botanical tree (plant organism)
tree₂ (E1, θ=295.2°, r=0.4)  → graph-theory tree (data structure)
tree₃ (C4, θ=194.4°, r=0.5)  → family tree (genealogical)
tree₄ (E4, θ=338.4°, r=0.8)  → decision tree (constructed system)
```

**Context disambiguation:** When a polysemous word appears in text, the correct
sense is resolved by computing the circular mean of context word angles and selecting
the sense whose anchor is nearest:

```python
context_centroid = circular_mean([angle(w) for w in context_words])
selected_sense = min(senses, key=lambda s: angular_distance(s.theta, context_centroid))
```

---

## 8. Quality Assurance Criteria

A coordinate entry is certified when it satisfies all of:

| Rule | Condition |
|------|-----------|
| θ range | 0.0 ≤ θ < 360.0 |
| r range | 0.0 ≤ r ≤ 1.0 |
| η value | η ∈ {0°, 90°, 180°, 270°} |
| Energy bounds | −60.0 ≤ E(n,T) ≤ 10.0 |
| Domain consistency | domain matches θ range |
| Subcategory consistency | subcategory code matches θ subrange |
| r/depth coherence | |r − r_expected(n)| ≤ 0.15 |
| Anti-bias | passes anti_bias_protocol v1.1 |
