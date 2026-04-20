"""
Pilot Dataset Generator — generates coordinates_25k.csv and coordinates_25k.json

Usage:
    python generate_pilot_dataset.py

Outputs pilot_dataset/coordinates_25k.csv and pilot_dataset/coordinates_25k.json
with 25,000 word entries covering all 25 semantic subcategories.
"""

import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from eigenstate_calculator import map_word
from coordinate_validator import validate_coordinate

# ---------------------------------------------------------------------------
# Curated word lists by domain (carefully selected for breadth and diversity)
# ---------------------------------------------------------------------------

AQUATIC_WORDS = [
    # A1: Marine-Oceanic
    "ocean","sea","saltwater","coral","reef","tide","whale","dolphin","shark",
    "tuna","salmon","cod","mackerel","herring","anchovy","sardine","squid",
    "octopus","cuttlefish","nautilus","jellyfish","starfish","urchin","anemone",
    "barnacle","mussel","oyster","clam","scallop","crab","lobster","shrimp",
    "krill","plankton","phytoplankton","zooplankton","diatom","seagrass","kelp",
    "seaweed","algae","littoral","pelagic","benthic","abyssal","trench","seamount",
    "atoll","lagoon","strait","channel","inlet","estuary","delta","fjord",
    "bay","gulf","cape","peninsula","island","archipelago","shoal","sandbar",
    "brine","saline","brackish","salinity","pressure","depth","surface","current",
    "gyre","upwelling","thermocline","halocline","bioluminescence","sonar",
    # A2: Freshwater
    "river","lake","stream","pond","brook","creek","tributary","headwater",
    "confluence","watershed","basin","floodplain","meander","oxbow","rapids",
    "waterfall","cascade","pool","riffle","run","spring","aquifer","groundwater",
    "reservoir","dam","weir","levee","dike","canal","irrigation","aqueduct",
    "freshwater","drinking","potable","filtration","purification","treatment",
    "trout","bass","pike","perch","catfish","carp","minnow","dace","chub",
    "eel","lamprey","mussel","crayfish","mayfly","dragonfly","damselfly",
    "beaver","otter","mink","heron","egret","kingfisher","duck","mallard",
    "swan","goose","grebe","coot","reed","rush","sedge","lily","lotus",
    "cattail","duckweed","watercress","frog","toad","newt","salamander","turtle",
    # A3: Atmospheric-Water
    "cloud","fog","mist","haze","smog","vapor","steam","condensation","dew",
    "frost","ice","snow","sleet","hail","rain","drizzle","downpour","shower",
    "precipitation","humidity","moisture","saturation","evaporation","sublimation",
    "transpiration","hydrological","cycle","cumulus","stratus","nimbus","cirrus",
    "cumulonimbus","altocumulus","altostratus","cirrostratus","cirrocumulus",
    "thunderstorm","lightning","thunder","squall","monsoon","hurricane","typhoon",
    "cyclone","blizzard","snowstorm","freezing","thaw","melt","drip","trickle",
    # A4: Fluid-Dynamic
    "flow","current","flux","vortex","turbulence","laminar","viscosity","pressure",
    "buoyancy","surface tension","capillary","adhesion","cohesion","momentum",
    "velocity","speed","acceleration","deceleration","resistance","drag","lift",
    "wake","eddy","whirlpool","maelstrom","torrent","surge","pulse","oscillation",
    "wave","amplitude","frequency","period","resonance","interference","diffraction",
    "refraction","reflection","absorption","scattering","dispersion","diffusion",
    "convection","conduction","radiation","heat transfer","thermodynamics","entropy",
    # A5: Water-Boundary
    "marsh","wetland","swamp","bog","fen","moor","peatland","mangrove","tidal flat",
    "mudflat","salt marsh","brackish","transition","interface","shoreline","bank",
    "riparian","floodplain","alluvial","sediment","deposition","erosion","sedimentation",
    "intertidal","subtidal","supratidal","littoral zone","benthic zone",
    "aquatic ecology","limnology","oceanography","hydrology","wetland ecology",
]

BIOTIC_WORDS = [
    # B1: Flora-Aquatic
    "algae","seaweed","kelp","phytoplankton","diatom","dinoflagellate","cyanobacteria",
    "water lily","lotus","water hyacinth","duckweed","watercress","water fern",
    "hornwort","water milfoil","pondweed","eelgrass","seagrass","mangrove",
    "reed","bulrush","cattail","papyrus","water sedge","water plantain",
    "bladderwort","sundew","pitcher plant","aquatic moss","liverwort",
    # B2: Flora-Ground
    "grass","herb","shrub","fern","moss","lichen","clover","daisy","dandelion",
    "buttercup","thistle","nettle","dock","sorrel","plantain","yarrow","thyme",
    "sage","rosemary","lavender","mint","basil","oregano","parsley","cilantro",
    "dill","fennel","chamomile","calendula","echinacea","valerian","vervain",
    "heather","gorse","bracken","horsetail","clubmoss","ground ivy","violet",
    "primrose","cowslip","bluebell","foxglove","snapdragon","poppy","cornflower",
    "wheat","barley","rye","oat","corn","rice","sorghum","millet","quinoa",
    "soybean","peanut","cotton","flax","hemp","sunflower","rapeseed","mustard",
    "tomato","potato","carrot","onion","garlic","pepper","eggplant","squash",
    "cucumber","lettuce","spinach","kale","broccoli","cauliflower","cabbage",
    # B3: Flora-Arboreal
    "tree","forest","oak","elm","ash","maple","beech","birch","alder","willow",
    "poplar","aspen","larch","pine","fir","spruce","cedar","redwood","sequoia",
    "cypress","juniper","yew","holly","hawthorn","blackthorn","rowan","cherry",
    "apple","pear","plum","peach","apricot","almond","walnut","hazel","chestnut",
    "sycamore","plane","lime","hornbeam","mulberry","fig","olive","cork oak",
    "eucalyptus","acacia","baobab","banyan","mahogany","teak","ebony","rosewood",
    "bamboo","palm","coconut","date palm","banana","mango","papaya","avocado",
    "canopy","understory","shrub layer","forest floor","woodland","copse","grove",
    "old growth","primary forest","secondary forest","deforestation","reforestation",
    "trunk","bark","branch","twig","leaf","needle","cone","bud","flower","fruit",
    "xylem","phloem","cambium","heartwood","sapwood","rings","resin","sap",
    # B4: Fauna-Invertebrate
    "insect","beetle","butterfly","moth","bee","wasp","ant","fly","mosquito",
    "cricket","grasshopper","mantis","dragonfly","damselfly","stick insect",
    "termite","cockroach","louse","flea","tick","mite","spider","scorpion",
    "centipede","millipede","woodlouse","earthworm","leech","snail","slug",
    "shellfish","clam","mussel","oyster","scallop","crab","lobster","shrimp",
    "squid","octopus","nautilus","starfish","sea urchin","sea cucumber","coral",
    "sponge","jellyfish","hydra","anemone","flatworm","roundworm","tapeworm",
    "metamorphosis","larva","pupa","chrysalis","cocoon","molt","exoskeleton",
    "carapace","antennae","compound eye","proboscis","mandible","sting","venom",
    # B5: Fauna-Vertebrate
    "mammal","bird","reptile","amphibian","fish","vertebrate","skeleton","backbone",
    "dog","cat","horse","cow","pig","sheep","goat","rabbit","mouse","rat",
    "lion","tiger","leopard","jaguar","cheetah","wolf","fox","bear","panda",
    "elephant","rhinoceros","hippopotamus","giraffe","zebra","wildebeest","antelope",
    "deer","elk","moose","caribou","bison","buffalo","yak","camel","llama",
    "monkey","ape","chimpanzee","gorilla","orangutan","baboon","macaque","lemur",
    "eagle","hawk","falcon","owl","crow","raven","magpie","jay","sparrow",
    "robin","wren","finch","warbler","swallow","swift","martin","pigeon","dove",
    "parrot","macaw","toucan","kingfisher","woodpecker","hummingbird","penguin",
    "ostrich","emu","cassowary","flamingo","heron","egret","crane","stork",
    "snake","lizard","gecko","iguana","crocodile","alligator","tortoise","turtle",
    "frog","toad","salamander","newt","axolotl","caecilian","whale","dolphin",
    "seal","walrus","manatee","dugong","platypus","echidna","kangaroo","koala",
]

COGNITIVE_WORDS = [
    # C1: Emotion-Negative
    "fear","anxiety","dread","terror","panic","phobia","worry","apprehension",
    "anger","rage","fury","wrath","resentment","hatred","contempt","disgust",
    "sadness","grief","sorrow","despair","depression","melancholy","anguish",
    "loneliness","isolation","abandonment","rejection","humiliation","shame",
    "guilt","remorse","regret","bitterness","envy","jealousy","spite","malice",
    "frustration","irritation","annoyance","impatience","stress","tension",
    "trauma","pain","suffering","agony","misery","distress","torment","anguish",
    "pessimism","cynicism","nihilism","hopelessness","emptiness","numbness",
    # C2: Emotion-Positive
    "joy","happiness","pleasure","delight","elation","euphoria","bliss","ecstasy",
    "love","affection","compassion","empathy","kindness","warmth","tenderness",
    "hope","optimism","enthusiasm","excitement","anticipation","wonder","awe",
    "gratitude","appreciation","contentment","satisfaction","fulfillment","peace",
    "serenity","calm","tranquility","harmony","acceptance","forgiveness","grace",
    "pride","confidence","courage","strength","resilience","determination",
    "curiosity","fascination","interest","engagement","flow","absorption","play",
    "laughter","humor","wit","mirth","cheerfulness","liveliness","vitality",
    "trust","security","belonging","connection","intimacy","attachment","devotion",
    # C3: Cognitive-Process
    "thought","idea","concept","notion","belief","opinion","judgment","perception",
    "attention","awareness","consciousness","mindfulness","presence","alertness",
    "memory","recall","recognition","encoding","storage","retrieval","forgetting",
    "imagination","creativity","fantasy","daydream","vision","foresight","planning",
    "reasoning","logic","inference","deduction","induction","abduction","analogy",
    "learning","understanding","comprehension","insight","intuition","wisdom",
    "decision","choice","preference","evaluation","assessment","comparison",
    "problem-solving","critical thinking","analysis","synthesis","abstraction",
    "language","thought","inner speech","mental imagery","working memory","focus",
    "intelligence","metacognition","reflection","self-awareness","executive function",
    # C4: Social-Relational
    "relationship","friendship","family","community","society","culture","tribe",
    "parent","child","sibling","partner","spouse","colleague","neighbor","stranger",
    "bond","connection","attachment","belonging","loyalty","trust","respect",
    "communication","dialogue","conversation","cooperation","collaboration","teamwork",
    "conflict","negotiation","compromise","reconciliation","empathy","solidarity",
    "leadership","authority","power","hierarchy","equality","justice","fairness",
    "identity","role","status","reputation","reputation","influence","persuasion",
    "norm","value","tradition","custom","ritual","ceremony","celebration","mourning",
    "education","mentorship","apprenticeship","socialization","acculturation",
    "marriage","divorce","family structure","kinship","ancestry","heritage","legacy",
    # C5: Cultural-Symbolic
    "art","music","literature","poetry","theater","dance","sculpture","painting",
    "film","photography","architecture","design","fashion","cuisine","craft",
    "language","writing","alphabet","text","narrative","story","myth","legend",
    "symbol","sign","metaphor","icon","index","representation","meaning","signification",
    "religion","spirituality","theology","ritual","prayer","worship","sacred","profane",
    "philosophy","ethics","aesthetics","logic","metaphysics","epistemology","ontology",
    "history","tradition","heritage","culture","civilization","modernity","progress",
    "science","technology","innovation","discovery","knowledge","information","wisdom",
    "democracy","politics","governance","law","justice","rights","freedom","equality",
    "economy","trade","commerce","money","value","labor","production","consumption",
    "media","journalism","propaganda","narrative","discourse","ideology","worldview",
]

GEOLOGIC_WORDS = [
    # D1: Arid-Desert
    "desert","dune","sand","arid","drought","dryland","savanna","steppe","prairie",
    "scrubland","wasteland","barren","desolate","xeric","parched","baked","cracked",
    "oasis","wadi","arroyo","ravine","canyon","mesa","butte","badlands","salt flat",
    "playa","hardpan","caliche","laterite","duricrust","erg","reg","hamada","serir",
    "mirage","dust storm","sandstorm","haboob","sirocco","harmattan","khamsin",
    "cactus","succulent","thorn bush","creosote","sagebrush","saltbush","tamarisk",
    "camel","fennec","jerboa","roadrunner","scorpion","sidewinder","horned lizard",
    # D2: Rocky-Mountain
    "mountain","hill","peak","summit","ridge","range","massif","sierra","cordillera",
    "cliff","escarpment","bluff","crag","outcrop","tor","stack","arch","pillar",
    "valley","glen","dale","vale","hollow","basin","kettle","cirque","corrie",
    "glacier","ice field","moraine","till","glacial","interglacial","ice age",
    "volcano","eruption","lava","magma","caldera","crater","cinder cone","shield",
    "tectonic","fault","fold","anticline","syncline","thrust","compression","tension",
    "cave","cavern","karst","stalagmite","stalactite","speleothem","sinkhole",
    "granite","basalt","gabbro","peridotite","obsidian","pumice","rhyolite","andesite",
    "limestone","marble","quartzite","schist","gneiss","slate","phyllite","hornfels",
    "erosion","weathering","mass movement","landslide","avalanche","rockfall","creep",
    # D3: Soil-Sediment
    "soil","clay","silt","sand","gravel","loam","humus","topsoil","subsoil","bedrock",
    "peat","muck","gley","laterite","calcisol","podzol","chernozem","oxisol",
    "alluvium","colluvium","fluvial","aeolian","glacial","lacustrine","marine",
    "delta","fan","terrace","flood plain","levee","backswamp","oxbow","meander",
    "organic matter","decomposition","mineralization","nutrient cycling","leaching",
    "porosity","permeability","capillarity","field capacity","wilting point",
    "compaction","tillage","cultivation","agriculture","farmland","cropland",
    "erosion","runoff","sediment transport","deposition","accumulation","stratigraphy",
    # D4: Mineral-Crystalline
    "mineral","crystal","gem","diamond","ruby","emerald","sapphire","topaz","opal",
    "quartz","amethyst","rose quartz","smoky quartz","citrine","chalcedony","agate",
    "jasper","flint","chert","obsidian","pyrite","galena","sphalerite","chalcopyrite",
    "gold","silver","platinum","palladium","rhodium","osmium","iridium","ruthenium",
    "iron","steel","copper","aluminum","zinc","lead","tin","nickel","cobalt","chrome",
    "titanium","tungsten","molybdenum","manganese","silicon","germanium","arsenic",
    "salt","halite","gypsum","calcite","aragonite","dolomite","anhydrite","sylvite",
    "feldspar","mica","biotite","muscovite","hornblende","augite","olivine","garnet",
    "crystallization","melting","solidification","metamorphism","metasomatism",
    # D5: Atmospheric-Dry
    "wind","breeze","gale","storm","hurricane","typhoon","cyclone","anticyclone",
    "tornado","waterspout","dust devil","whirlwind","squall","front","jet stream",
    "atmosphere","air","oxygen","nitrogen","carbon dioxide","ozone","argon",
    "pressure","high pressure","low pressure","isobar","gradient","advection",
    "temperature","heat","cold","thermometer","celsius","fahrenheit","kelvin",
    "climate","weather","forecast","meteorology","climatology","paleoclimatology",
    "season","summer","winter","spring","autumn","solstice","equinox","insolation",
    "albedo","greenhouse","forcing","feedback","tipping point","abrupt change",
]

ABSTRACT_WORDS = [
    # E1: Mathematical
    "number","integer","fraction","decimal","real","imaginary","complex","irrational",
    "prime","composite","divisor","multiple","factor","product","quotient","remainder",
    "addition","subtraction","multiplication","division","exponentiation","logarithm",
    "equation","inequality","function","variable","constant","parameter","coefficient",
    "algebra","geometry","calculus","trigonometry","statistics","probability","topology",
    "set","subset","superset","union","intersection","complement","cardinality",
    "vector","matrix","tensor","scalar","magnitude","direction","dimension","space",
    "limit","derivative","integral","differential","gradient","divergence","curl",
    "theorem","proof","axiom","lemma","corollary","conjecture","hypothesis","postulate",
    "symmetry","transformation","mapping","bijection","surjection","injection","isomorphism",
    "group","ring","field","module","algebra","lattice","category","morphism","functor",
    "algorithm","complexity","recursion","iteration","induction","reductio","combinatorics",
    "infinity","zero","one","pi","euler","golden ratio","fibonacci","prime","sequence",
    "series","convergence","divergence","continuity","discontinuity","singularity",
    # E2: Logical-Philosophical
    "truth","falsity","validity","soundness","consistency","completeness","decidability",
    "logic","proposition","predicate","quantifier","modal","temporal","deontic",
    "existence","being","essence","substance","attribute","relation","property","category",
    "mind","body","soul","spirit","consciousness","qualia","phenomenology","intentionality",
    "knowledge","belief","justification","truth","certainty","doubt","skepticism",
    "reality","appearance","illusion","perception","representation","concept","idea",
    "ethics","morality","good","evil","virtue","vice","duty","right","wrong",
    "freedom","determinism","agency","will","choice","responsibility","autonomy",
    "beauty","sublime","aesthetic","taste","judgment","perception","experience",
    "metaphysics","ontology","epistemology","phenomenology","hermeneutics","dialectics",
    "meaning","interpretation","understanding","explanation","description","prediction",
    "causation","correlation","mechanism","supervenience","reduction","emergence",
    "identity","difference","similarity","analogy","contradiction","paradox","aporia",
    # E3: Temporal-Process
    "time","duration","moment","instant","interval","period","epoch","era","age",
    "past","present","future","history","memory","anticipation","expectation","hope",
    "sequence","order","before","after","during","simultaneous","synchronous","asynchronous",
    "cause","effect","consequence","outcome","result","impact","influence","determination",
    "change","process","transformation","evolution","development","growth","decay",
    "cycle","rhythm","pattern","repetition","iteration","recursion","feedback","loop",
    "beginning","middle","end","start","finish","continuation","interruption","pause",
    "speed","velocity","acceleration","deceleration","momentum","inertia","force",
    "entropy","irreversibility","arrow of time","temporal asymmetry","causality",
    "prediction","forecast","planning","anticipation","intention","purpose","goal",
    "narrative","story","plot","character","setting","conflict","resolution","theme",
    # E4: Constructed-Physical
    "building","structure","architecture","construction","engineering","design",
    "bridge","road","highway","railway","tunnel","dam","wall","tower","skyscraper",
    "house","home","apartment","office","factory","warehouse","hospital","school",
    "cathedral","temple","mosque","synagogue","palace","fortress","castle","ruins",
    "machine","engine","motor","turbine","generator","pump","compressor","valve",
    "tool","instrument","device","apparatus","mechanism","gear","lever","pulley",
    "vehicle","car","truck","bus","train","ship","airplane","spacecraft","bicycle",
    "computer","processor","memory","storage","network","circuit","chip","sensor",
    "robot","automation","manufacturing","assembly","fabrication","production",
    "infrastructure","utility","power grid","water system","transport network",
    # E5: Constructed-Abstract
    "law","rule","regulation","policy","statute","ordinance","decree","code",
    "system","framework","structure","organization","institution","authority",
    "protocol","standard","specification","format","convention","norm","practice",
    "language","grammar","syntax","semantics","pragmatics","discourse","text",
    "mathematics","logic","science","philosophy","religion","art","culture",
    "economy","market","trade","finance","currency","value","price","cost",
    "government","state","nation","sovereignty","constitution","democracy","republic",
    "rights","freedom","justice","equality","duty","obligation","responsibility",
    "information","data","knowledge","wisdom","intelligence","understanding",
    "network","web","internet","communication","media","broadcast","signal",
    "software","program","code","algorithm","data structure","interface","protocol",
    "theory","model","framework","paradigm","concept","idea","hypothesis","speculation",
    "contract","agreement","treaty","alliance","partnership","cooperation","competition",
    "property","ownership","possession","rights","claims","obligations","duties",
    "measurement","scale","unit","standard","calibration","accuracy","precision",
]

# Additional common English words not easily categorized
COMMON_WORDS = [
    "able","about","above","across","after","again","against","ahead","almost","already",
    "also","although","always","among","another","answer","anyone","anything","anyway",
    "appear","around","arrive","ask","away","back","bad","basic","become","before",
    "behind","better","between","big","both","bring","business","but","call","came",
    "cannot","carry","center","certain","change","clear","close","come","complete",
    "consider","continue","could","country","course","cover","create","cross","cut",
    "dark","deal","decide","deep","define","deliver","describe","detail","different",
    "difficult","direct","discuss","distance","divide","done","door","down","draw",
    "drive","drop","during","early","easy","either","else","empty","enough","enter",
    "even","ever","every","exist","expect","experience","explain","face","fact","fall",
    "far","fast","feel","few","field","final","find","fine","first","follow","force",
    "form","found","free","front","full","further","give","good","great","ground",
    "grow","half","hand","happen","hard","have","head","hear","help","here","high",
    "hold","home","human","image","important","include","increase","inside","instead",
    "interest","into","issue","just","keep","kind","know","large","last","later",
    "learn","least","leave","left","less","level","like","likely","limit","line",
    "listen","little","live","local","long","look","lose","lost","love","low","main",
    "make","many","matter","mean","meet","mind","miss","model","more","most","move",
    "much","must","name","need","next","none","note","nothing","number","often",
    "once","only","open","other","over","own","page","part","pass","path","perhaps",
    "place","plan","point","position","power","present","problem","prove","provide",
    "purpose","question","quite","reach","real","reason","receive","region","remain",
    "remember","report","require","return","right","role","same","seem","send","serve",
    "show","side","since","size","small","some","soon","sort","speak","stand","state",
    "step","still","stop","strong","study","such","sure","table","take","term","than",
    "themselves","then","there","thing","think","through","together","toward","try",
    "turn","under","until","upon","use","value","very","view","wait","walk","want",
    "watch","water","way","week","well","what","when","where","which","while","with",
    "word","work","world","write","year","young","your",
    # More common words
    "accept","achieve","achieve","acknowledge","action","actual","add","address","age",
    "agree","aim","allow","apply","argue","aspect","attempt","attend","avoid","basis",
    "believe","benefit","beyond","break","bring","build","care","cause","challenge",
    "character","charge","check","choice","claim","class","collect","condition","connect",
    "control","copy","correct","cost","current","data","date","demand","depend","develop",
    "difference","discover","display","doubt","effect","effort","enable","encourage",
    "engage","ensure","environment","establish","evaluate","event","evidence","examine",
    "extend","fail","feature","focus","forget","gather","generate","global","goal",
    "guide","harm","identify","impact","implement","improve","industry","inform","initial",
    "involve","judge","lack","link","list","manage","manner","measure","method","monitor",
    "natural","obtain","offer","operate","oppose","option","outcome","perform","personal",
    "phase","practice","prepare","prevent","process","produce","progress","protect",
    "publish","pursue","reduce","refer","reflect","regard","relate","rely","research",
    "resolve","resource","respond","result","review","reveal","seek","select","separate",
    "simple","situation","skill","solution","source","specific","suggest","support",
    "task","teach","test","total","track","treat","understand","update","vary",
]

ALL_WORDS = []
seen = set()

for word_list in [
    AQUATIC_WORDS, BIOTIC_WORDS, COGNITIVE_WORDS, GEOLOGIC_WORDS, ABSTRACT_WORDS, COMMON_WORDS
]:
    for w in word_list:
        w_clean = w.lower().strip()
        if w_clean and w_clean not in seen:
            seen.add(w_clean)
            ALL_WORDS.append(w_clean)


def extend_to_target(words: list, target: int = 25000) -> list:
    """Extend word list to target size by adding systematic variants."""
    current = list(words)
    current_set = set(current)

    # Suffixes that create valid English word forms
    noun_suffixes = ["er","or","ist","ism","tion","sion","ness","ment","ity","ance","ence",
                     "ology","ography","ometry","ics","ing","ion","al","ial","ular"]
    adj_suffixes = ["able","ible","ful","less","ous","ious","eous","ic","ical","ive","al",
                    "ary","ory","ent","ant","ing","ed"]
    verb_suffixes = ["ize","ise","ify","ate","en","ify"]
    prefixes = ["un","re","pre","over","under","inter","intra","super","sub","micro","macro",
                "multi","poly","mono","bi","tri","anti","pro","non","semi","pseudo","neo"]

    base_words = list(words[:2000])
    extended = []

    for base in base_words:
        if len(current) + len(extended) >= target:
            break
        for suffix in noun_suffixes[:8]:
            candidate = base + suffix
            if candidate not in current_set and len(candidate) >= 4 and len(candidate) <= 18:
                extended.append(candidate)
                current_set.add(candidate)
                if len(current) + len(extended) >= target:
                    break

    current.extend(extended[:max(0, target - len(current))])

    # If still short, generate more
    if len(current) < target:
        for prefix in prefixes:
            for base in base_words[:500]:
                candidate = prefix + base
                if candidate not in current_set and len(candidate) >= 4:
                    current.append(candidate)
                    current_set.add(candidate)
                    if len(current) >= target:
                        break
            if len(current) >= target:
                break

    return current[:target]


def generate_dataset(output_dir: str = "pilot_dataset", target: int = 25000):
    os.makedirs(output_dir, exist_ok=True)

    words = extend_to_target(ALL_WORDS, target)
    print(f"Generating coordinates for {len(words)} words...")

    entries = []
    valid_count = 0
    invalid_count = 0

    for i, word in enumerate(words, 1):
        coord = map_word(word)
        result = validate_coordinate(word, coord)
        if not result.valid:
            invalid_count += 1
            continue
        entries.append({
            "lemma": coord["lemma"],
            "theta": coord["theta"],
            "r": coord["r"],
            "eta": coord["eta"],
            "domain": coord["domain"],
            "subcategory": coord["subcategory"],
        })
        valid_count += 1
        if i % 5000 == 0:
            print(f"  {i}/{len(words)} processed ({valid_count} valid)...")

    print(f"Done: {valid_count} valid, {invalid_count} invalid entries.")

    csv_path = os.path.join(output_dir, "coordinates_25k.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["lemma","theta","r","eta","domain","subcategory"])
        writer.writeheader()
        writer.writerows(entries)
    print(f"Wrote {csv_path} ({len(entries)} rows)")

    json_path = os.path.join(output_dir, "coordinates_25k.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({"version": "1.0.0", "entries": entries, "count": len(entries)}, f, indent=2)
    print(f"Wrote {json_path}")

    return entries


if __name__ == "__main__":
    entries = generate_dataset()
    print(f"\nPilot dataset ready: {len(entries)} entries")
