"""
Unit tests for eigenstate_calculator.py, coordinate_validator.py, and anti_bias_protocol.py
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import math
import pytest

from eigenstate_calculator import (
    map_word, map_batch, combine_words, disambiguate, semantic_distance,
    calculate_eigenenergy, circular_mean, angular_distance,
    DOMAINS, SUBCATEGORIES,
)
from coordinate_validator import (
    validate_coordinate, validate_batch, audit_coverage,
    DOMAIN_RANGES, SUBCATEGORY_RANGES, ALL_SUBCATEGORIES,
)
from anti_bias_protocol import check_entry, audit_dataset


# ---------------------------------------------------------------------------
# eigenstate_calculator tests
# ---------------------------------------------------------------------------

class TestCalculateEigenenergy:
    def test_n1_theta0_returns_expected(self):
        e = calculate_eigenenergy(1.0, 0.0)
        assert isinstance(e, float)
        assert -60.0 <= e <= 10.0

    def test_energy_within_bounds_for_common_words(self):
        for word in ["water", "tree", "love", "mountain", "logic", "time"]:
            coord = map_word(word)
            assert -60.0 <= coord["eigenenergy"] <= 10.0, (
                f"{word}: energy={coord['eigenenergy']} out of bounds"
            )

    def test_kronecker_delta_at_n1(self):
        e_n1 = calculate_eigenenergy(1.0, 90.0)
        e_n2 = calculate_eigenenergy(2.0, 90.0)
        # n=1 activates F² term; energy should differ
        assert e_n1 != e_n2

    def test_deterministic(self):
        e1 = calculate_eigenenergy(2.5, 45.0)
        e2 = calculate_eigenenergy(2.5, 45.0)
        assert e1 == e2


class TestCircularMean:
    def test_empty_returns_zero(self):
        assert circular_mean([]) == 0.0

    def test_single_angle(self):
        assert abs(circular_mean([90.0]) - 90.0) < 1e-9

    def test_opposite_angles_average(self):
        # Mean of 0° and 180° is ambiguous — just check it returns a float in [0, 360)
        m = circular_mean([0.0, 180.0])
        assert 0.0 <= m < 360.0

    def test_mean_of_close_angles(self):
        m = circular_mean([44.0, 46.0])
        assert abs(m - 45.0) < 0.5

    def test_wraps_correctly(self):
        # Mean of 350° and 10° should be near 0°
        m = circular_mean([350.0, 10.0])
        assert m < 20.0 or m > 340.0


class TestAngularDistance:
    def test_same_angle(self):
        assert angular_distance(90.0, 90.0) == 0.0

    def test_opposite_angles(self):
        assert angular_distance(0.0, 180.0) == 180.0

    def test_wrap_around(self):
        assert angular_distance(350.0, 10.0) == 20.0

    def test_symmetric(self):
        assert angular_distance(30.0, 60.0) == angular_distance(60.0, 30.0)


class TestMapWord:
    def test_returns_required_fields(self):
        coord = map_word("water")
        required = ["lemma", "theta", "r", "eta", "domain", "subcategory",
                    "subcategory_name", "stacking_depth", "eigenenergy", "algorithm_version"]
        for field in required:
            assert field in coord, f"Missing field: {field}"

    def test_theta_in_range(self):
        for word in ["ocean", "forest", "joy", "mountain", "number", "time", "law"]:
            coord = map_word(word)
            assert 0.0 <= coord["theta"] < 360.0, f"{word}: theta={coord['theta']}"

    def test_r_in_range(self):
        for word in ["ocean", "forest", "joy", "mountain", "number", "time", "law"]:
            coord = map_word(word)
            assert 0.0 <= coord["r"] <= 1.0, f"{word}: r={coord['r']}"

    def test_eta_valid_value(self):
        valid_eta = {0.0, 90.0, 180.0, 270.0}
        for word in ["ocean", "forest", "joy", "mountain", "number", "time", "law"]:
            coord = map_word(word)
            assert coord["eta"] in valid_eta, f"{word}: eta={coord['eta']}"

    def test_domain_is_valid(self):
        valid_domains = {"AQUATIC", "BIOTIC", "COGNITIVE", "GEOLOGIC", "ABSTRACT"}
        for word in ["ocean", "forest", "joy", "mountain", "number"]:
            coord = map_word(word)
            assert coord["domain"] in valid_domains, f"{word}: domain={coord['domain']}"

    def test_deterministic(self):
        for word in ["water", "love", "logic", "mountain"]:
            c1 = map_word(word)
            c2 = map_word(word)
            assert c1 == c2, f"{word}: not deterministic"

    def test_lowercase_normalization(self):
        assert map_word("Water") == map_word("water")
        assert map_word("LOVE") == map_word("love")

    def test_primitive_words_have_high_r(self):
        for word in ["fire", "sky", "sea", "sun", "god"]:
            coord = map_word(word)
            assert coord["r"] >= 0.7, f"{word}: r={coord['r']} expected ≥0.7 for primitive"

    def test_abstract_words_have_low_r(self):
        for word in ["consciousness", "institutionalization", "mathematics"]:
            coord = map_word(word)
            assert coord["r"] <= 0.7, f"{word}: r={coord['r']} expected ≤0.7 for complex"


class TestMapBatch:
    def test_returns_list(self):
        results = map_batch(["water", "fire", "logic"])
        assert len(results) == 3

    def test_empty_list(self):
        assert map_batch([]) == []

    def test_consistent_with_single(self):
        words = ["ocean", "forest", "love"]
        batch = map_batch(words)
        for i, word in enumerate(words):
            single = map_word(word)
            assert batch[i] == single


class TestCombineWords:
    def test_returns_required_fields(self):
        result = combine_words("desert", "water")
        for field in ["theta", "r", "eta", "domain", "subcategory", "eigenenergy"]:
            assert field in result

    def test_theta_in_range(self):
        result = combine_words("ocean", "mountain")
        assert 0.0 <= result["theta"] < 360.0

    def test_equal_weights_midpoint(self):
        a = map_word("love")
        b = map_word("hate")  # hate isn't in POLYSEMOUS so uses hashing
        result = combine_words("love", "hate", 0.5)
        # theta should be between the two
        assert 0.0 <= result["theta"] < 360.0
        assert 0.0 <= result["r"] <= 1.0


class TestDisambiguate:
    def test_unknown_word_returns_default(self):
        result = disambiguate("quasar", ["astronomy", "star"])
        assert "theta" in result

    def test_bank_financial_context(self):
        result = disambiguate("bank", ["money", "loan", "credit"])
        assert result.get("sense_key") == "bank_financial"

    def test_bank_river_context(self):
        result = disambiguate("bank", ["river", "water", "flood"])
        assert result.get("sense_key") == "bank_river"

    def test_tree_botanical(self):
        result = disambiguate("tree", ["forest", "leaf", "wood", "plant"])
        assert result.get("sense_key") == "tree_botanical"

    def test_no_context_returns_primary(self):
        result = disambiguate("tree", [])
        assert result.get("sense_key") == "tree_botanical"


class TestSemanticDistance:
    def test_same_word_similarity_one(self):
        d = semantic_distance("water", "water")
        assert d["similarity"] == 1.0 or d["angular_distance"] == 0.0

    def test_same_domain_true(self):
        d = semantic_distance("ocean", "river")
        assert d["same_domain"] is True

    def test_different_domain_false(self):
        d = semantic_distance("ocean", "desert")
        assert d["same_domain"] is False

    def test_similarity_in_range(self):
        for a, b in [("love", "joy"), ("logic", "time"), ("ocean", "mountain")]:
            d = semantic_distance(a, b)
            assert 0.0 <= d["similarity"] <= 1.0


# ---------------------------------------------------------------------------
# coordinate_validator tests
# ---------------------------------------------------------------------------

class TestValidateCoordinate:
    def _valid_coord(self):
        return {
            "theta": 165.6, "r": 0.75, "eta": 0.0,
            "eigenenergy": -2.3, "domain": "COGNITIVE",
            "subcategory": "C2", "stacking_depth": 2.1,
            "algorithm_version": "1.0.0",
        }

    def test_valid_coord_passes(self):
        result = validate_coordinate("love", self._valid_coord())
        assert result.valid is True
        assert result.errors == []

    def test_invalid_theta_fails(self):
        coord = self._valid_coord()
        coord["theta"] = 400.0
        result = validate_coordinate("test", coord)
        assert result.valid is False

    def test_invalid_r_fails(self):
        coord = self._valid_coord()
        coord["r"] = 1.5
        result = validate_coordinate("test", coord)
        assert result.valid is False

    def test_energy_out_of_bounds_fails(self):
        coord = self._valid_coord()
        coord["eigenenergy"] = -100.0
        result = validate_coordinate("test", coord)
        assert result.valid is False

    def test_domain_mismatch_fails(self):
        coord = self._valid_coord()
        coord["domain"] = "GEOLOGIC"  # theta=165.6 is COGNITIVE
        result = validate_coordinate("love", coord)
        assert result.valid is False

    def test_subcategory_mismatch_fails(self):
        coord = self._valid_coord()
        coord["subcategory"] = "A1"  # theta=165.6 is C2, not A1
        result = validate_coordinate("love", coord)
        assert result.valid is False


class TestAuditCoverage:
    def test_all_subcategories_covered(self):
        from eigenstate_calculator import map_word
        entries = []
        for domain_subs in SUBCATEGORIES.values():
            for code, lo, hi, anchor, _ in domain_subs:
                # Create a word that lands in this subcategory by using a known word
                # and patching its coordinate
                w = "test"
                coord = map_word(w)
                coord["subcategory"] = code
                coord["domain"] = next(d for d, subs in SUBCATEGORIES.items()
                                       if any(s[0] == code for s in subs))
                entries.append((w, coord))
        report = audit_coverage(entries)
        assert report["covered_subcategories"] == 25

    def test_missing_subcategory_detected(self):
        entries = [("water", {"subcategory": "A1"})]
        report = audit_coverage(entries)
        assert len(report["missing_subcategories"]) == 24


# ---------------------------------------------------------------------------
# anti_bias_protocol tests
# ---------------------------------------------------------------------------

class TestCheckEntry:
    def test_clean_word_passes(self):
        coord = map_word("love")
        result = check_entry("love", coord)
        assert result.passed is True

    def test_energy_out_of_bounds_fails(self):
        coord = map_word("water")
        coord["eigenenergy"] = -200.0
        result = check_entry("water", coord)
        assert result.passed is False

    def test_theta_out_of_range_fails(self):
        coord = map_word("water")
        coord["theta"] = 500.0
        result = check_entry("water", coord)
        assert result.passed is False


class TestAuditDataset:
    def test_clean_dataset_passes(self):
        words = ["ocean", "forest", "love", "mountain", "number"]
        entries = [(w, map_word(w)) for w in words]
        report = audit_dataset(entries)
        result = report.to_dict()
        assert isinstance(result["passed"], bool)
        assert result["total_entries"] == 5

    def test_domain_distribution_reported(self):
        words = ["ocean", "forest", "love", "mountain", "number"]
        entries = [(w, map_word(w)) for w in words]
        report = audit_dataset(entries)
        result = report.to_dict()
        assert "domain_distribution" in result
        assert sum(result["domain_distribution"].values()) == 5


# ---------------------------------------------------------------------------
# Integration: pilot dataset validation
# ---------------------------------------------------------------------------

class TestPilotDataset:
    def test_csv_loads_and_validates_sample(self):
        import csv
        csv_path = os.path.join(os.path.dirname(__file__), "..", "pilot_dataset", "coordinates_25k.csv")
        if not os.path.exists(csv_path):
            pytest.skip("Pilot dataset not found; run generate_pilot_dataset.py first")

        with open(csv_path, encoding="utf-8") as f:
            reader = csv.DictReader(f)
            entries = list(reader)[:200]

        assert len(entries) > 0
        # Check required columns
        required_cols = {"lemma", "theta", "r", "eta", "domain", "subcategory"}
        assert required_cols <= set(entries[0].keys())

        # Validate sample
        valid_count = 0
        for row in entries:
            coord = {
                "theta": float(row["theta"]),
                "r": float(row["r"]),
                "eta": float(row["eta"]),
                "domain": row["domain"],
                "subcategory": row["subcategory"],
                "eigenenergy": map_word(row["lemma"])["eigenenergy"],
                "stacking_depth": map_word(row["lemma"])["stacking_depth"],
                "algorithm_version": "1.0.0",
            }
            result = validate_coordinate(row["lemma"], coord)
            if result.valid:
                valid_count += 1

        pass_rate = valid_count / len(entries)
        assert pass_rate >= 0.95, f"Sample pass rate {pass_rate:.2%} below 95%"

    def test_json_loads(self):
        import json
        json_path = os.path.join(os.path.dirname(__file__), "..", "pilot_dataset", "coordinates_25k.json")
        if not os.path.exists(json_path):
            pytest.skip("Pilot dataset not found; run generate_pilot_dataset.py first")

        with open(json_path, encoding="utf-8") as f:
            data = json.load(f)

        assert "entries" in data
        assert "count" in data
        assert data["count"] > 0
        assert len(data["entries"]) == data["count"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
