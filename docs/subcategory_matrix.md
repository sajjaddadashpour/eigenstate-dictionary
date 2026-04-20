# Subcategory Classification Matrix

**Version:** 1.0.0  
**Total subcategories:** 25 (5 domains × 5 subcategories each)  
**Subcategory width:** 14.4° per subcategory

---

## Full Matrix

| Code | Domain | Name | θ Range | Anchor θ | Example Words |
|------|--------|------|---------|----------|---------------|
| **A1** | AQUATIC | Marine-Oceanic | 0.0° – 14.4° | 7.2° | ocean, sea, coral, tide, whale, dolphin, shark, jellyfish |
| **A2** | AQUATIC | Freshwater | 14.4° – 28.8° | 21.6° | river, lake, stream, pond, rain, spring, aquifer, delta |
| **A3** | AQUATIC | Atmospheric-Water | 28.8° – 43.2° | 36.0° | cloud, fog, mist, dew, frost, snow, vapor, humidity |
| **A4** | AQUATIC | Fluid-Dynamic | 43.2° – 57.6° | 50.4° | flow, current, vortex, wave, turbulence, flux, viscosity |
| **A5** | AQUATIC | Water-Boundary | 57.6° – 72.0° | 64.8° | marsh, wetland, estuary, mangrove, **water** (canonical) |
| **B1** | BIOTIC | Flora-Aquatic | 72.0° – 86.4° | 79.2° | algae, seaweed, kelp, water lily, reed, cattail |
| **B2** | BIOTIC | Flora-Ground | 86.4° – 100.8° | 93.6° | grass, herb, fern, moss, clover, wheat, corn, potato |
| **B3** | BIOTIC | Flora-Arboreal | 100.8° – 115.2° | 108.0° | **tree** (botanical), forest, oak, pine, birch, trunk, bark |
| **B4** | BIOTIC | Fauna-Invertebrate | 115.2° – 129.6° | 122.4° | insect, beetle, bee, spider, worm, coral, jellyfish |
| **B5** | BIOTIC | Fauna-Vertebrate | 129.6° – 144.0° | 136.8° | mammal, bird, fish, dog, eagle, whale, frog, snake |
| **C1** | COGNITIVE | Emotion-Negative | 144.0° – 158.4° | 151.2° | fear, anger, grief, despair, anxiety, trauma, hatred |
| **C2** | COGNITIVE | Emotion-Positive | 158.4° – 172.8° | 165.6° | **love** (canonical), joy, hope, gratitude, peace, bliss |
| **C3** | COGNITIVE | Cognitive-Process | 172.8° – 187.2° | 180.0° | thought, belief, memory, perception, consciousness |
| **C4** | COGNITIVE | Social-Relational | 187.2° – 201.6° | 194.4° | family, friendship, community, society, bond, trust |
| **C5** | COGNITIVE | Cultural-Symbolic | 201.6° – 216.0° | 208.8° | art, language, ritual, myth, religion, music, poetry |
| **D1** | GEOLOGIC | Arid-Desert | 216.0° – 230.4° | 223.2° | **desert** (225° canonical), dune, sand, arid, wasteland |
| **D2** | GEOLOGIC | Rocky-Mountain | 230.4° – 244.8° | 237.6° | mountain, cliff, cave, rock, granite, volcano, canyon |
| **D3** | GEOLOGIC | Soil-Sediment | 244.8° – 259.2° | 252.0° | soil, clay, silt, sand, loam, humus, sediment, mud |
| **D4** | GEOLOGIC | Mineral-Crystalline | 259.2° – 273.6° | 266.4° | crystal, gem, diamond, gold, iron, copper, quartz |
| **D5** | GEOLOGIC | Atmospheric-Dry | 273.6° – 288.0° | 280.8° | wind, storm, drought, heat, cold, hurricane, climate |
| **E1** | ABSTRACT | Mathematical | 288.0° – 302.4° | 295.2° | number, equation, set, proof, algebra, geometry, pi |
| **E2** | ABSTRACT | Logical-Philosophical | 302.4° – 316.8° | 309.6° | truth, logic, being, existence, ethics, beauty, mind |
| **E3** | ABSTRACT | Temporal-Process | 316.8° – 331.2° | 324.0° | time, change, sequence, cause, evolution, cycle |
| **E4** | ABSTRACT | Constructed-Physical | 331.2° – 345.6° | 338.4° | building, bridge, machine, tool, road, computer |
| **E5** | ABSTRACT | Constructed-Abstract | 345.6° – 360.0° | 352.8° | law, system, protocol, software, grammar, economy |

---

## Domain Boundaries and Cross-Domain Concepts

Concepts near domain boundaries often carry dual membership:

| Boundary | θ | Cross-domain concept examples |
|----------|---|-------------------------------|
| AQUATIC / BIOTIC | 72° | "water" (A5 canonical) — the life-enabling fluid |
| BIOTIC / COGNITIVE | 144° | "instinct", "sensation", "pain" |
| COGNITIVE / GEOLOGIC | 216° | "memory" (as landscape), "depth" |
| GEOLOGIC / ABSTRACT | 288° | "pattern" (in rock = natural algorithm) |
| ABSTRACT / AQUATIC | 360°/0° | "cycle", "renewal", "origin" |

---

## Subcategory Width and Precision

Each subcategory spans exactly 14.4° (one-fifth of a 72° domain sector).

At maximum dataset scale (170,000 entries):
- Average density: ~6,800 entries per domain
- Average density: ~1,360 entries per subcategory

The 14.4° subcategory width provides sufficient resolution for disambiguating closely
related concepts within the same semantic family while maintaining categorical stability.

---

## Polysemous Word Placement Rules

When a word has senses in multiple subcategories:

1. **Primary sense (sense 1):** Placed at the most frequent/prototypical subcategory anchor
2. **Secondary senses:** Placed at other subcategory anchors, ordered by angular proximity to sense 1
3. **Tertiary senses and beyond:** Ordered by decreasing angular distance from sense 1

The subscript notation `word₁`, `word₂`, `word₃` encodes sense priority (1 = primary).

---

## Coverage Requirements

A valid dataset release must cover all 25 subcategories. Coverage is validated by:

```python
from coordinate_validator import audit_coverage
coverage = audit_coverage(entries)
assert coverage['fully_covered'], f"Missing: {coverage['missing_subcategories']}"
```
