"""
Context Disambiguation Example — Eigenstate Dictionary

Demonstrates how polysemous words resolve to different eigenstate coordinates
based on surrounding context words.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from eigenstate_calculator import map_word, disambiguate, POLYSEMOUS

print("=== Context-Based Sense Disambiguation ===\n")
print("Polysemous words map to different coordinates depending on context.\n")

def show_disambiguation(word: str, context_sets: list):
    print(f"Word: '{word}'")
    print(f"Default (no context): theta={map_word(word)['theta']}  "
          f"domain={map_word(word)['domain']}")
    print()

    for label, context in context_sets:
        result = disambiguate(word, context)
        print(f"  Context [{label}]:")
        print(f"    words = {context}")
        print(f"    sense = {result.get('sense_key', 'default')}")
        print(f"    theta={result['theta']}  domain={result['domain']}  "
              f"subcat={result['subcategory']} ({result['subcategory_name']})")
        print(f"    overlap={result.get('context_overlap', 0)} keyword matches")
    print()


show_disambiguation("bank", [
    ("financial context",  ["money", "loan", "account", "credit"]),
    ("geographical context", ["river", "flood", "water", "stream"]),
    ("no context", []),
])

show_disambiguation("light", [
    ("illumination context", ["lamp", "sun", "dark", "bright", "shine"]),
    ("weight context",       ["heavy", "carry", "load", "weight"]),
    ("no context", []),
])

show_disambiguation("tree", [
    ("botanical context",   ["plant", "forest", "leaf", "wood", "bark"]),
    ("computer science",    ["graph", "node", "algorithm", "data", "computer"]),
    ("genealogy context",   ["ancestor", "family", "heritage", "genealogy"]),
    ("no context", []),
])

show_disambiguation("run", [
    ("physical movement",   ["walk", "jog", "sprint", "exercise", "fast"]),
    ("software context",    ["execute", "start", "program", "code", "software"]),
    ("no context", []),
])

# --- Show all known polysemous words ---
print("=" * 60)
print(f"\nKnown polysemous words in this dataset: {len(POLYSEMOUS)}")
for word, senses in POLYSEMOUS.items():
    sense_summary = " | ".join(f"{sk} (theta={t})" for sk, t, _ in senses)
    print(f"  {word}: {sense_summary}")

print()
print("To add more polysemous entries, extend POLYSEMOUS in eigenstate_calculator.py.")
print("Each sense requires: (sense_key, anchor_theta, [disambiguation_keywords])")
