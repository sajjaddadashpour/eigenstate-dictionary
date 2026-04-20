"""
eigenstate-dict CLI — command-line interface for the eigenstate-dictionary SDK.

Usage:
    eigenstate-dict map ocean
    eigenstate-dict batch water tree love mountain
    eigenstate-dict distance love hate
    eigenstate-dict combine water fire
    eigenstate-dict disambiguate bank --context money loan credit
    eigenstate-dict validate ocean
"""

import argparse
import json
import sys

from eigenstate_dictionary._calculator import (
    map_word, map_batch, combine_words, disambiguate, semantic_distance,
)
from eigenstate_dictionary._validator import validate_coordinate


def _print_json(obj):
    print(json.dumps(obj, indent=2))


def cmd_map(args):
    _print_json(map_word(args.word))


def cmd_batch(args):
    _print_json(map_batch(args.words))


def cmd_distance(args):
    _print_json(semantic_distance(args.word_a, args.word_b))


def cmd_combine(args):
    weight = args.weight if args.weight is not None else 0.5
    _print_json(combine_words(args.word_a, args.word_b, weight_a=weight))


def cmd_disambiguate(args):
    context = args.context if args.context else []
    _print_json(disambiguate(args.word, context))


def cmd_validate(args):
    coord = map_word(args.word)
    result = validate_coordinate(args.word, coord)
    _print_json(result.to_dict())


def main():
    parser = argparse.ArgumentParser(
        prog="eigenstate-dict",
        description="Eigenstate Dictionary — prismatic semantic coordinate SDK",
    )
    parser.add_argument("--version", action="version", version="%(prog)s 1.0.0")
    sub = parser.add_subparsers(dest="command", required=True)

    p_map = sub.add_parser("map", help="Map a single word to its eigenstate coordinate")
    p_map.add_argument("word")
    p_map.set_defaults(func=cmd_map)

    p_batch = sub.add_parser("batch", help="Map multiple words to their eigenstate coordinates")
    p_batch.add_argument("words", nargs="+")
    p_batch.set_defaults(func=cmd_batch)

    p_dist = sub.add_parser("distance", help="Semantic distance between two words")
    p_dist.add_argument("word_a")
    p_dist.add_argument("word_b")
    p_dist.set_defaults(func=cmd_distance)

    p_comb = sub.add_parser("combine", help="Hybrid eigenstate for a compound concept")
    p_comb.add_argument("word_a")
    p_comb.add_argument("word_b")
    p_comb.add_argument("--weight", type=float, default=None,
                        help="Weight of word_a [0.0–1.0]; default 0.5")
    p_comb.set_defaults(func=cmd_combine)

    p_dis = sub.add_parser("disambiguate", help="Resolve polysemy using context words")
    p_dis.add_argument("word")
    p_dis.add_argument("--context", nargs="*", default=[],
                       help="Context words for sense selection")
    p_dis.set_defaults(func=cmd_disambiguate)

    p_val = sub.add_parser("validate", help="Validate a word's coordinate against QA rules")
    p_val.add_argument("word")
    p_val.set_defaults(func=cmd_validate)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
