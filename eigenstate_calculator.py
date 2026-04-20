"""
Eigenstate Dictionary Calculator — Phase 1 Engine (v1.0.0)

Maps English words to eigenstate coordinates E(w) = (theta, r, eta) in a 360°
prismatic semantic space divided into 5 primary domains and 25 subcategories.

Coordinate semantics:
    theta (θ)  : primary angle [0°, 360°) — domain family membership
    r          : radial magnitude [0.0, 1.0] — conceptual concreteness/specificity
    eta (η)    : harmonic phase [0°, 360°) — semantic nuance within subcategory

Domain ranges (72° sectors):
    AQUATIC  :   0° –  72°
    BIOTIC   :  72° – 144°
    COGNITIVE: 144° – 216°
    GEOLOGIC : 216° – 288°
    ABSTRACT : 288° – 360°
"""

import math
from typing import Dict, List, Optional, Tuple

__version__ = "1.0.0"
ALGORITHM_VER = "1.0.0"
R_REFLECTION = 0.98889694
F_SQUARED = -39.84


# ---------------------------------------------------------------------------
# Domain / subcategory tables
# ---------------------------------------------------------------------------

DOMAINS: List[Tuple[str, float, float]] = [
    ("AQUATIC",   0.0,   72.0),
    ("BIOTIC",   72.0,  144.0),
    ("COGNITIVE",144.0, 216.0),
    ("GEOLOGIC", 216.0, 288.0),
    ("ABSTRACT", 288.0, 360.0),
]

SUBCATEGORIES: Dict[str, List[Tuple[str, float, float, float, str]]] = {
    "AQUATIC": [
        ("A1",  0.0,  14.4,  7.2, "Marine-Oceanic"),
        ("A2", 14.4,  28.8, 21.6, "Freshwater"),
        ("A3", 28.8,  43.2, 36.0, "Atmospheric-Water"),
        ("A4", 43.2,  57.6, 50.4, "Fluid-Dynamic"),
        ("A5", 57.6,  72.0, 64.8, "Water-Boundary"),
    ],
    "BIOTIC": [
        ("B1",  72.0,  86.4,  79.2, "Flora-Aquatic"),
        ("B2",  86.4, 100.8,  93.6, "Flora-Ground"),
        ("B3", 100.8, 115.2, 108.0, "Flora-Arboreal"),
        ("B4", 115.2, 129.6, 122.4, "Fauna-Invertebrate"),
        ("B5", 129.6, 144.0, 136.8, "Fauna-Vertebrate"),
    ],
    "COGNITIVE": [
        ("C1", 144.0, 158.4, 151.2, "Emotion-Negative"),
        ("C2", 158.4, 172.8, 165.6, "Emotion-Positive"),
        ("C3", 172.8, 187.2, 180.0, "Cognitive-Process"),
        ("C4", 187.2, 201.6, 194.4, "Social-Relational"),
        ("C5", 201.6, 216.0, 208.8, "Cultural-Symbolic"),
    ],
    "GEOLOGIC": [
        ("D1", 216.0, 230.4, 223.2, "Arid-Desert"),
        ("D2", 230.4, 244.8, 237.6, "Rocky-Mountain"),
        ("D3", 244.8, 259.2, 252.0, "Soil-Sediment"),
        ("D4", 259.2, 273.6, 266.4, "Mineral-Crystalline"),
        ("D5", 273.6, 288.0, 280.8, "Atmospheric-Dry"),
    ],
    "ABSTRACT": [
        ("E1", 288.0, 302.4, 295.2, "Mathematical"),
        ("E2", 302.4, 316.8, 309.6, "Logical-Philosophical"),
        ("E3", 316.8, 331.2, 324.0, "Temporal-Process"),
        ("E4", 331.2, 345.6, 338.4, "Constructed-Physical"),
        ("E5", 345.6, 360.0, 352.8, "Constructed-Abstract"),
    ],
}

# Semantic keyword sets for domain classification
_OPPOSITION = frozenset({
    "no","not","never","destroy","kill","hate","war","death","evil","wrong",
    "false","deny","void","dark","absence","nothing","against","oppose","ruin",
    "break","shatter","collapse","fail","loss","defeat","decay","rot","corrupt",
})
_LOVE = frozenset({
    "love","peace","care","trust","compassion","kindness","grace","joy","heal",
    "sacred","beauty","light","hope","kind","gentle","mercy","bliss","warmth",
    "affection","devotion","gratitude","harmony","serenity","tender","cherish",
})
_NOURISHMENT = frozenset({
    "bread","food","eat","drink","nourish","feed","sustain","grow","life","fruit",
    "seed","milk","flesh","body","health","medicine","rest","nutrient","harvest",
    "crop","grain","protein","vitamin","calorie","diet","cook","bake","feast",
})
_FLOW = frozenset({
    "water","blood","tide","cycle","season","breath","wave","time","flow",
    "river","stream","current","flux","liquid","fluid","pour","drift","surge",
    "circulate","pulse","ripple","cascade","torrent","creek","brook",
})
_STRUCTURE = frozenset({
    "wall","law","edge","limit","end","boundary","rule","order","form",
    "structure","border","frame","barrier","threshold","perimeter","fence",
    "constraint","restriction","regulation","standard","code","norm",
})
_GROWTH = frozenset({
    "build","create","expand","learn","begin","make","new","open","rise",
    "discover","develop","cultivate","progress","advance","innovate","invent",
    "construct","establish","found","initiate","launch","start","generate",
})
_TRANSFORM = frozenset({
    "change","evolve","melt","shift","adapt","convert","process","reform",
    "develop","transition","transform","alter","modify","adjust","morph",
    "metamorphose","transmute","rearrange","restructure","update","revise",
})
_ABSTRACT = frozenset({
    "zero","one","true","infinite","pure","null","all","every","logic",
    "concept","idea","theory","principle","axiom","theorem","proof","infinity",
    "existence","essence","being","consciousness","reality","abstraction","notion",
})
_PRIMITIVE = frozenset({
    "death","birth","void","fire","earth","sky","sea","sun","moon","war",
    "rain","snow","ice","mud","god","man","age","act","day","god","night",
    "wind","stone","tree","leaf","root","blood","bone","skin","eye","hand",
})
_AQUATIC = frozenset({
    "ocean","sea","lake","river","stream","pond","bay","gulf","fjord","estuary",
    "marsh","swamp","wetland","coral","reef","wave","tide","current","surf",
    "spray","foam","brine","salt","fresh","aquifer","well","spring","flood",
    "delta","tributary","watershed","basin","coast","shore","beach","cliff",
    "underwater","submarine","aquatic","marine","nautical","pelagic","littoral",
    "fish","whale","dolphin","shark","seal","otter","crab","lobster","jellyfish",
    "seaweed","algae","plankton","kelp","mangrove","reed","lily","lotus",
    "cloud","fog","mist","dew","vapor","humidity","precipitation","snow","rain",
    "hail","sleet","ice","glacier","iceberg","frost","condensation","evaporation",
})
_BIOTIC = frozenset({
    "tree","forest","plant","flower","grass","herb","shrub","bush","vine",
    "fern","moss","fungus","mushroom","bark","trunk","branch","leaf","root",
    "seed","pollen","nectar","fruit","berry","nut","cone","spore","bud","bloom",
    "animal","mammal","bird","reptile","insect","spider","worm","beetle","bee",
    "butterfly","moth","ant","fly","mosquito","wasp","cricket","grasshopper",
    "dog","cat","horse","cow","sheep","pig","goat","rabbit","mouse","rat",
    "lion","tiger","bear","wolf","fox","deer","elk","moose","elephant","giraffe",
    "monkey","ape","gorilla","chimpanzee","eagle","hawk","owl","crow","sparrow",
    "robin","penguin","parrot","frog","toad","snake","lizard","turtle","crocodile",
    "ecology","ecosystem","habitat","species","evolution","adaptation","symbiosis",
    "predator","prey","herbivore","carnivore","omnivore","parasite","host",
    "photosynthesis","respiration","metabolism","reproduction","genetics","dna",
})
_COGNITIVE = frozenset({
    "mind","brain","thought","idea","belief","memory","dream","imagination",
    "consciousness","perception","sensation","emotion","feeling","mood","affect",
    "anger","fear","grief","sadness","anxiety","depression","stress","trauma",
    "joy","happiness","pleasure","satisfaction","pride","love","hope","wonder",
    "curiosity","creativity","intelligence","wisdom","knowledge","understanding",
    "language","speech","communication","meaning","symbol","sign","metaphor",
    "culture","art","music","literature","poetry","story","myth","ritual",
    "society","community","friendship","family","relationship","bond","trust",
    "identity","self","ego","personality","character","virtue","value","ethics",
    "morality","conscience","freedom","justice","equality","dignity","rights",
    "politics","democracy","power","authority","leadership","governance","law",
    "religion","spirituality","faith","prayer","meditation","soul","spirit",
})
_GEOLOGIC = frozenset({
    "desert","dune","sand","arid","dry","barren","wasteland","savanna","steppe",
    "mountain","hill","valley","canyon","gorge","ravine","cliff","ridge","peak",
    "volcano","crater","plateau","mesa","butte","escarpment","bluff","tor",
    "rock","stone","boulder","pebble","gravel","slate","granite","limestone",
    "marble","basalt","obsidian","flint","quartz","feldspar","mica","shale",
    "soil","clay","silt","loam","humus","topsoil","sediment","mud","dirt",
    "mineral","crystal","gem","diamond","ruby","emerald","sapphire","opal",
    "gold","silver","iron","copper","aluminum","zinc","lead","tin","platinum",
    "coal","oil","gas","petroleum","methane","carbon","nitrogen","oxygen",
    "wind","storm","gale","hurricane","tornado","cyclone","typhoon","blizzard",
    "drought","heat","cold","temperature","pressure","atmosphere","climate",
    "earthquake","fault","tectonic","seismic","eruption","lava","magma","ash",
    "cave","cavern","grotto","tunnel","passage","underground","subterranean",
})
_ABSTRACT_WORDS = frozenset({
    "number","integer","fraction","decimal","equation","formula","variable",
    "function","graph","matrix","vector","dimension","space","coordinate",
    "theorem","proof","axiom","lemma","corollary","hypothesis","conjecture",
    "logic","truth","false","predicate","proposition","inference","deduction",
    "philosophy","ontology","epistemology","metaphysics","ethics","aesthetics",
    "time","duration","moment","instant","period","interval","sequence","order",
    "cause","effect","consequence","reason","purpose","intention","goal",
    "system","network","protocol","algorithm","code","program","software",
    "machine","engine","tool","device","instrument","mechanism","apparatus",
    "building","bridge","road","tower","wall","arch","dome","structure",
    "language","grammar","syntax","semantics","pragmatics","phonology","morphology",
    "mathematics","geometry","algebra","calculus","statistics","probability",
    "physics","chemistry","biology","astronomy","geology","psychology","sociology",
})

_ALL_SETS = [
    (_AQUATIC, "aquatic"), (_BIOTIC, "biotic"), (_COGNITIVE, "cognitive"),
    (_GEOLOGIC, "geologic"), (_ABSTRACT_WORDS, "abstract"),
    (_OPPOSITION, "cognitive"), (_LOVE, "cognitive"), (_NOURISHMENT, "biotic"),
    (_FLOW, "aquatic"), (_STRUCTURE, "abstract"), (_GROWTH, "abstract"),
    (_TRANSFORM, "abstract"), (_ABSTRACT, "abstract"), (_PRIMITIVE, None),
]

POLYSEMOUS: Dict[str, List[Tuple[str, float, List[str]]]] = {
    "bank":  [("bank_financial", 295.2, ["money","loan","credit","account","finance"]),
              ("bank_river",      21.6, ["river","water","stream","shore","flood"])],
    "light": [("light_illumination", 295.2, ["lamp","sun","dark","shine","bright"]),
              ("light_weight",       252.0, ["heavy","carry","load","weight"])],
    "tree":  [("tree_botanical",  108.0, ["plant","forest","leaf","wood","branch"]),
              ("tree_data",       295.2, ["graph","node","algorithm","data","computer"]),
              ("tree_family",     194.4, ["ancestor","genealogy","family","heritage"]),
              ("tree_decision",   338.4, ["decision","branch","outcome","choice"])],
    "water": [("water_substance",  64.8, ["liquid","flow","drink","river","ocean"]),
              ("water_verb",       50.4, ["pour","irrigate","wet","spray","drench"])],
    "run":   [("run_movement",    122.4, ["walk","jog","sprint","fast","exercise"]),
              ("run_operation",   338.4, ["execute","start","program","code","software"])],
    "set":   [("set_collection",  309.6, ["group","collection","series","list","category"]),
              ("set_action",      338.4, ["place","put","position","arrange","configure"])],
    "bar":   [("bar_drink",       208.8, ["pub","beer","alcohol","drink","tavern"]),
              ("bar_law",         352.8, ["lawyer","court","legal","attorney","judge"]),
              ("bar_obstruction", 338.4, ["block","barrier","prevent","stop","obstacle"])],
}


# ---------------------------------------------------------------------------
# Core mathematical engine
# ---------------------------------------------------------------------------

def calculate_eigenenergy(n: float, theta_degrees: float) -> float:
    """E(n,T) = 0.5*(T/n)² + R*(1-cos(T)) + F²*(1/n²)*δ(n,1)"""
    t_rad = theta_degrees * math.pi / 180.0
    kronecker = 1 if abs(n - 1.0) < 1e-9 else 0
    return (
        0.5 * (t_rad / n) ** 2
        + R_REFLECTION * (1.0 - math.cos(t_rad))
        + F_SQUARED * (1.0 / n ** 2) * kronecker
    )


def circular_mean(angles_deg: List[float]) -> float:
    """Compute the circular mean of a list of angles in degrees."""
    if not angles_deg:
        return 0.0
    sin_sum = sum(math.sin(math.radians(a)) for a in angles_deg)
    cos_sum = sum(math.cos(math.radians(a)) for a in angles_deg)
    mean_rad = math.atan2(sin_sum, cos_sum)
    return math.degrees(mean_rad) % 360.0


def angular_distance(a: float, b: float) -> float:
    """Minimum angular distance between two angles (degrees)."""
    d = abs(a - b) % 360.0
    return d if d <= 180.0 else 360.0 - d


# ---------------------------------------------------------------------------
# Word → coordinate derivation
# ---------------------------------------------------------------------------

def _word_hash(word: str) -> int:
    h = 0
    for c in word.lower():
        h = (h * 31 + ord(c)) & 0xFFFFFF
    return h


def _word_hash_offset(word: str) -> float:
    return (_word_hash(word) % 1000) * 0.001


def _derive_stacking_depth(word: str) -> float:
    w = word.lower()
    if w in _PRIMITIVE or len(w) <= 3:
        base = 1.0
    elif w in (_LOVE | _FLOW | {"fear", "pain", "anger", "grief", "joy", "hope", "birth"}):
        base = 2.1
    else:
        syllables = max(1, len(w) // 3)
        table = {1: 2.5, 2: 3.0, 3: 3.8, 4: 4.2}
        base = table.get(syllables, 5.0 + (syllables - 5) * 0.2)
    return round(base + _word_hash_offset(word) * 0.3, 4)


def _derive_r(stacking_depth: float) -> float:
    """Map stacking depth to radial magnitude r ∈ [0.05, 0.99]."""
    r = max(0.05, min(0.99, 1.05 - (stacking_depth - 1.0) * 0.18))
    return round(r, 4)


def _derive_theta(word: str) -> float:
    w = word.lower()
    if w in _OPPOSITION:
        return 180.0
    if w in _LOVE:
        return 165.6
    if w in _NOURISHMENT:
        return 162.0
    if w in _FLOW:
        return 64.8
    if w in _STRUCTURE:
        return 352.8
    if w in _GROWTH:
        return 338.4
    if w in _TRANSFORM:
        return 45.0
    if w in _ABSTRACT:
        return 0.0

    # Domain-set membership: score each word set
    domain_scores: Dict[str, float] = {}
    for word_set, domain_hint in _ALL_SETS:
        if domain_hint and w in word_set:
            domain_scores[domain_hint] = domain_scores.get(domain_hint, 0) + 1

    if domain_scores:
        best_domain = max(domain_scores, key=domain_scores.get)
        domain_map = {
            "aquatic": 36.0, "biotic": 108.0, "cognitive": 180.0,
            "geologic": 252.0, "abstract": 324.0,
        }
        base_theta = domain_map.get(best_domain, 180.0)
        offset = (_word_hash(w) % 720) * 0.1 - 36.0
        return round((base_theta + offset) % 360.0, 2)

    # Hash-based assignment for unlisted words
    h = _word_hash(w)
    # Bias toward COGNITIVE domain (most common in natural language)
    sector_weights = [1.0, 1.2, 2.0, 0.9, 1.1]
    total = sum(sector_weights)
    cumulative = 0.0
    sector_choice = 0
    selector = (h % 1000) / 1000.0 * total
    for i, sw in enumerate(sector_weights):
        cumulative += sw
        if selector <= cumulative:
            sector_choice = i
            break
    domain_start = sector_choice * 72.0
    offset = ((_word_hash(w[1:] if len(w) > 1 else w) % 720)) * 0.1
    return round((domain_start + offset % 72.0) % 360.0, 2)


def _derive_eta(word: str, theta: float) -> float:
    """Assign harmonic phase: 0°=prototypical, 90°=process, 180°=negation, 270°=collective."""
    w = word.lower()
    if w in _OPPOSITION:
        return 180.0
    if w[-3:] in ("ing", "ion", "ate") or w[-2:] in ("ly", "al"):
        return 90.0
    if w in _PRIMITIVE or w[-1:] in ("s",) and len(w) > 3:
        return 270.0
    h = _word_hash(w)
    eta_choices = [0.0, 90.0, 180.0, 270.0]
    return eta_choices[h % 4]


def _get_domain_and_subcategory(theta: float) -> Tuple[str, str, str]:
    """Return (domain, subcategory_code, subcategory_name) for a given theta."""
    theta = theta % 360.0
    for domain, start, end in DOMAINS:
        if start <= theta < end or (end == 360.0 and theta == 0.0):
            for code, sub_start, sub_end, anchor, name in SUBCATEGORIES[domain]:
                if sub_start <= theta < sub_end or (sub_end >= 360.0 and theta >= sub_start):
                    return domain, code, name
            return domain, f"{domain[0]}?", "Unknown"
    return "ABSTRACT", "E5", "Constructed-Abstract"


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def map_word(word: str) -> Dict:
    """
    Map a single English word to its eigenstate coordinate.

    Returns:
        dict with keys: lemma, theta, r, eta, domain, subcategory,
                        subcategory_name, eigenenergy, algorithm_version
    """
    w = word.lower().strip()
    n = _derive_stacking_depth(w)
    theta = _derive_theta(w)
    r = _derive_r(n)
    eta = _derive_eta(w, theta)
    domain, subcat_code, subcat_name = _get_domain_and_subcategory(theta)
    energy = calculate_eigenenergy(n, theta)
    return {
        "lemma": w,
        "theta": theta,
        "r": r,
        "eta": eta,
        "domain": domain,
        "subcategory": subcat_code,
        "subcategory_name": subcat_name,
        "stacking_depth": n,
        "eigenenergy": round(energy, 6),
        "algorithm_version": ALGORITHM_VER,
    }


def map_batch(words: List[str]) -> List[Dict]:
    """Map a list of words to eigenstate coordinates."""
    return [map_word(w) for w in words]


def combine_words(word_a: str, word_b: str, weight_a: float = 0.5) -> Dict:
    """
    Compute the hybrid eigenstate coordinate for a compound concept.

    Uses weighted circular mean for theta and linear interpolation for r.
    weight_a controls dominance of word_a (0.5 = equal weight).
    """
    ca = map_word(word_a)
    cb = map_word(word_b)
    weight_b = 1.0 - weight_a

    # Weighted circular mean for theta
    sin_sum = weight_a * math.sin(math.radians(ca["theta"])) + weight_b * math.sin(math.radians(cb["theta"]))
    cos_sum = weight_a * math.cos(math.radians(ca["theta"])) + weight_b * math.cos(math.radians(cb["theta"]))
    theta_hybrid = math.degrees(math.atan2(sin_sum, cos_sum)) % 360.0

    r_hybrid = round(weight_a * ca["r"] + weight_b * cb["r"], 4)
    eta_hybrid = round((weight_a * ca["eta"] + weight_b * cb["eta"]) % 360.0, 1)

    domain, subcat_code, subcat_name = _get_domain_and_subcategory(theta_hybrid)
    n_combined = math.sqrt(ca["stacking_depth"] ** 2 + cb["stacking_depth"] ** 2)
    energy = calculate_eigenenergy(n_combined, theta_hybrid)

    return {
        "input_words": [word_a, word_b],
        "weights": [weight_a, weight_b],
        "theta": round(theta_hybrid, 2),
        "r": r_hybrid,
        "eta": eta_hybrid,
        "domain": domain,
        "subcategory": subcat_code,
        "subcategory_name": subcat_name,
        "eigenenergy": round(energy, 6),
        "combination_method": "weighted_circular_mean",
        "algorithm_version": ALGORITHM_VER,
    }


def disambiguate(word: str, context: List[str]) -> Dict:
    """
    Select the correct sense for a polysemous word given context.

    Returns the sense-specific coordinate for the word.
    """
    w = word.lower().strip()
    if w not in POLYSEMOUS:
        return map_word(w)

    ctx_set = {c.lower() for c in context}
    best_sense_key, best_theta, _ = POLYSEMOUS[w][0]
    best_overlap = 0

    for sense_key, anchor_theta, keywords in POLYSEMOUS[w]:
        overlap = len(ctx_set & set(keywords))
        if overlap > best_overlap:
            best_overlap = overlap
            best_sense_key = sense_key
            best_theta = anchor_theta

    coord = map_word(w)
    coord["sense_key"] = best_sense_key
    coord["theta"] = best_theta
    coord["r"] = _derive_r(_derive_stacking_depth(w))
    domain, subcat_code, subcat_name = _get_domain_and_subcategory(best_theta)
    coord["domain"] = domain
    coord["subcategory"] = subcat_code
    coord["subcategory_name"] = subcat_name
    coord["context_words"] = list(ctx_set)
    coord["context_overlap"] = best_overlap
    return coord


def semantic_distance(word_a: str, word_b: str) -> Dict:
    """
    Compute the semantic distance between two words.

    Returns angular distance, radial difference, and a similarity score [0,1].
    """
    ca = map_word(word_a)
    cb = map_word(word_b)
    angle_diff = angular_distance(ca["theta"], cb["theta"])
    r_diff = abs(ca["r"] - cb["r"])
    eta_diff = angular_distance(ca["eta"], cb["eta"])
    similarity = round(
        1.0 - (angle_diff / 180.0) * 0.7 - r_diff * 0.2 - (eta_diff / 180.0) * 0.1,
        4,
    )
    return {
        "word_a": word_a,
        "word_b": word_b,
        "angular_distance": round(angle_diff, 2),
        "radial_difference": round(r_diff, 4),
        "eta_difference": round(eta_diff, 2),
        "similarity": max(0.0, similarity),
        "same_domain": ca["domain"] == cb["domain"],
        "same_subcategory": ca["subcategory"] == cb["subcategory"],
    }
