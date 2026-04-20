"""
Basic Lookup Example — Eigenstate Dictionary

Demonstrates how to map English words to eigenstate coordinates.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from eigenstate_calculator import map_word, map_batch, semantic_distance

# --- Single word lookup ---

print("=== Single Word Lookup ===\n")

coord = map_word("water")
print(f"Word: {coord['lemma']}")
print(f"  theta  = {coord['theta']}°  (domain position)")
print(f"  r      = {coord['r']}   (concreteness: 0=abstract, 1=concrete)")
print(f"  eta    = {coord['eta']}°  (harmonic phase)")
print(f"  domain = {coord['domain']}")
print(f"  subcat = {coord['subcategory']} ({coord['subcategory_name']})")
print(f"  energy = {coord['eigenenergy']}")
print()

# --- Batch lookup ---

print("=== Batch Lookup ===\n")

words = ["ocean", "forest", "love", "mountain", "logic", "time", "justice", "crystal"]
results = map_batch(words)

print(f"{'Word':<12} {'theta':>7} {'r':>6} {'eta':>6}  {'domain':<12} {'subcategory'}")
print("-" * 65)
for c in results:
    print(f"{c['lemma']:<12} {c['theta']:>7.1f} {c['r']:>6.4f} {c['eta']:>6.1f}  {c['domain']:<12} {c['subcategory']}")

print()

# --- Semantic distance ---

print("=== Semantic Distance ===\n")

pairs = [
    ("ocean", "river"),
    ("ocean", "desert"),
    ("love", "hate"),
    ("tree", "forest"),
    ("logic", "emotion"),
    ("time", "change"),
]

print(f"{'Pair':<28} {'angle_diff':>10} {'similarity':>10}  same_domain")
print("-" * 70)
for a, b in pairs:
    d = semantic_distance(a, b)
    pair_label = f"{a} <-> {b}"
    print(
        f"{pair_label:<28} {d['angular_distance']:>10.1f} {d['similarity']:>10.4f}  {d['same_domain']}"
    )

print()
print("r semantics: 0.0=maximally abstract | 0.5=intermediate | 1.0=concrete/specific")
print("theta unit: degrees")
print("eta: 0°=prototypical | 90°=process | 180°=negation | 270°=collective")
