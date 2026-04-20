"""
Word Combination Example — Eigenstate Dictionary

Demonstrates how to compute hybrid eigenstate coordinates for compound concepts
using weighted circular mean interpolation.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from eigenstate_calculator import map_word, combine_words

print("=== Word Combination via Eigenstate Superposition ===\n")
print("Formula: theta_hybrid = atan2(sum(wi*sin(ti)), sum(wi*cos(ti)))  [weighted circular mean]")
print()

def show_combination(word_a: str, word_b: str, weight_a: float = 0.5, label: str = ""):
    ca = map_word(word_a)
    cb = map_word(word_b)
    combined = combine_words(word_a, word_b, weight_a)

    print("-" * 60)
    if label:
        print(f"  {label}")
    print(f"  {word_a}: theta={ca['theta']}  domain={ca['domain']} ({ca['subcategory']})")
    print(f"  {word_b}: theta={cb['theta']}  domain={cb['domain']} ({cb['subcategory']})")
    print(f"  hybrid (w={weight_a:.1f}/{1-weight_a:.1f}): theta={combined['theta']:.1f}  "
          f"r={combined['r']:.4f}  domain={combined['domain']} ({combined['subcategory']})")
    print()


# Equal-weight combinations (semantic midpoints)
show_combination("desert", "water", label="Oasis = desert + water")
show_combination("ocean", "sky", label="Horizon = ocean + sky")
show_combination("fire", "ice", label="Steam = fire + ice")
show_combination("life", "death", label="Cycle = life + death")

# Head-modifier compounds (dominant component = 0.65)
print("=== Asymmetric Compounds (dominant component weight = 0.65) ===\n")
show_combination("water", "color",   weight_a=0.65, label="Watercolor = water (dominant) + color")
show_combination("tree",  "house",   weight_a=0.65, label="Treehouse = tree (dominant) + house")
show_combination("logic", "emotion", weight_a=0.35, label="Empathy = emotion (dominant) + logic")
show_combination("earth", "science", weight_a=0.65, label="Geology = earth (dominant) + science")

# Three-way combination (chained)
print("=== Three-Way Combination (chained) ===\n")
ab = combine_words("sand", "stone", 0.5)
# Create a synthetic coord for the chained call
import eigenstate_calculator as ec

def combine_three(a: str, b: str, c: str, label: str = ""):
    ab_result = combine_words(a, b, 0.5)
    # Convert result to a word-like entry for display
    ca = map_word(a)
    cb = map_word(b)
    cc = map_word(c)

    ab_theta = ab_result["theta"]
    # Manual circular mean for three
    import math
    sin3 = (math.sin(math.radians(ca["theta"])) +
            math.sin(math.radians(cb["theta"])) +
            math.sin(math.radians(cc["theta"]))) / 3
    cos3 = (math.cos(math.radians(ca["theta"])) +
            math.cos(math.radians(cb["theta"])) +
            math.cos(math.radians(cc["theta"]))) / 3
    theta3 = math.degrees(math.atan2(sin3, cos3)) % 360.0
    r3 = (ca["r"] + cb["r"] + cc["r"]) / 3.0

    domain, subcat, subcat_name = ec._get_domain_and_subcategory(theta3)
    print(f"  {label}")
    print(f"    {a}: theta={ca['theta']}  |  {b}: theta={cb['theta']}  |  {c}: theta={cc['theta']}")
    print(f"  hybrid: theta={theta3:.1f}  r={r3:.4f}  domain={domain} ({subcat})")
    print()


combine_three("rock", "water", "wind", "Erosion = rock + water + wind")
combine_three("logic", "language", "culture", "Philosophy = logic + language + culture")
combine_three("seed", "soil", "rain", "Growth = seed + soil + rain")
