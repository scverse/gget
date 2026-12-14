import json
import unittest
from unittest.mock import patch

import pandas as pd
from gget.gget_opentargets import opentargets

from .from_json import from_json

# Load dictionary containing arguments and expected results
with open("./tests/fixtures/test_opentargets.json") as json_file:
    ot_dict = json.load(json_file)


class TestOpenTargets(unittest.TestCase, metaclass=from_json(ot_dict, opentargets)):
    pass  # all tests are loaded from json


# Sample of the current OpenTargets `baselineExpression.rows` response shape.
_BASELINE_EXPRESSION_ROWS = [
    {
        "tissueBiosample": {"biosampleId": "UBERON_0000007", "biosampleName": "pituitary gland"},
        "celltypeBiosample": None,
        "median": 0.066891,
        "min": 0.0,
        "q1": 0.028268,
        "q3": 0.142208,
        "max": 1.69407,
        "unit": "TPM",
        "datasourceId": "gtex",
        "datatypeId": "bulk rna-seq",
    },
    {
        "tissueBiosample": {"biosampleId": "UBERON_0002107", "biosampleName": "liver"},
        "celltypeBiosample": None,
        "median": 2.5,
        "min": 0.1,
        "q1": 1.0,
        "q3": 3.0,
        "max": 8.0,
        "unit": "TPM",
        "datasourceId": "gtex",
        "datatypeId": "bulk rna-seq",
    },
]


def _baseline_expression_response(rows):
    return {"data": {"target": {"baselineExpression": {"rows": rows}}}}


class TestOpenTargetsExpressionMocked(unittest.TestCase):
    """Network-free tests for the expression resource after OpenTargets moved baseline
    expression from the (now-empty) `expressions` field to `baselineExpression.rows`.

    The previous live, exact-match fixtures `test_opentargets_expression` and
    `test_opentargets_expression_no_limit` asserted the old per-tissue RNA shape
    (`tissue.id`, `rna.zscore`, ...) which no longer exists upstream; they were
    removed from tests/fixtures/test_opentargets.json and replaced by these
    deterministic mocked tests."""

    def test_expression_parses_baseline_rows(self):
        with patch(
            "gget.gget_opentargets.http_json",
            return_value=_baseline_expression_response(_BASELINE_EXPRESSION_ROWS),
        ):
            df = opentargets("ENSG00000169194", resource="expression", verbose=False)

        self.assertIsInstance(df, pd.DataFrame)
        self.assertEqual(len(df), 2)
        # Flattened biosample + summary-statistic columns are present
        self.assertIn("tissueBiosample.biosampleId", df.columns)
        self.assertIn("median", df.columns)
        self.assertIn("unit", df.columns)
        self.assertEqual(df.iloc[0]["tissueBiosample.biosampleId"], "UBERON_0000007")

    def test_expression_limit(self):
        with patch(
            "gget.gget_opentargets.http_json",
            return_value=_baseline_expression_response(_BASELINE_EXPRESSION_ROWS),
        ):
            df = opentargets("ENSG00000169194", resource="expression", limit=1, verbose=False)
        self.assertEqual(len(df), 1)

    def test_expression_json(self):
        with patch(
            "gget.gget_opentargets.http_json",
            return_value=_baseline_expression_response(_BASELINE_EXPRESSION_ROWS),
        ):
            result = opentargets("ENSG00000169194", resource="expression", json=True, verbose=False)
        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 2)

    def test_expression_empty_is_graceful(self):
        with patch(
            "gget.gget_opentargets.http_json",
            return_value=_baseline_expression_response([]),
        ):
            df = opentargets("ENSG00000169194", resource="expression", verbose=False)
        self.assertIsInstance(df, pd.DataFrame)
        self.assertEqual(len(df), 0)


def _paged_rows(resource, start, stop):
    if resource == "diseases":
        return [
            {"score": 1 - i / 1000, "disease": {"id": f"EFO_{i:07d}", "name": f"disease {i}", "description": "d"}}
            for i in range(start, stop)
        ]
    return [
        {
            "score": 1 - i / 1000,
            "count": 1,
            "sourceDatabase": "intact",
            "intA": "ENSP00000304915",
            "targetA": {"id": "ENSG00000169194", "approvedSymbol": "IL13"},
            "intABiologicalRole": "unspecified role",
            "speciesA": {"taxonId": 9606},
            "intB": f"P{i:05d}",
            "targetB": {"id": f"ENSG{i:011d}", "approvedSymbol": f"GENE{i}"},
            "intBBiologicalRole": "unspecified role",
            "speciesB": {"taxonId": 9606},
        }
        for i in range(start, stop)
    ]


def _fake_paged_api(resource, total):
    """Return a fake `http_json` serving `total` rows of `resource` page by page, and the list
    of (index, size) pairs it was called with."""
    field = {"diseases": "associatedDiseases", "interactions": "interactions"}[resource]
    calls = []

    def fake_http_json(method, url, json=None, **kwargs):
        variables = json["variables"]
        index, size = variables["index"], variables["size"]
        calls.append((index, size))
        start = index * size
        rows = _paged_rows(resource, start, min(start + size, total))
        return {"data": {"target": {field: {"count": total, "rows": rows}}}}

    return fake_http_json, calls


class TestOpenTargetsPaginationMocked(unittest.TestCase):
    """Network-free tests that `diseases` and `interactions` return every page of results
    instead of only the first one."""

    def _run(self, resource, total, page_size=2, **kwargs):
        fake, calls = _fake_paged_api(resource, total)
        with (
            patch("gget.gget_opentargets.http_json", side_effect=fake),
            patch("gget.gget_opentargets.MAX_PAGE_SIZE", page_size),
        ):
            result = opentargets("ENSG00000169194", resource=resource, verbose=False, **kwargs)
        return result, calls

    def test_all_pages_returned_without_limit(self):
        for resource, id_col in (("diseases", "disease.id"), ("interactions", "intB")):
            with self.subTest(resource=resource):
                df, calls = self._run(resource, total=5)
                self.assertEqual(len(df), 5)
                self.assertEqual(calls, [(0, 2), (1, 2), (2, 2)])
                expected = [
                    r["disease"]["id"] if resource == "diseases" else r["intB"] for r in _paged_rows(resource, 0, 5)
                ]
                self.assertEqual(df[id_col].tolist(), expected)

    def test_exact_multiple_of_page_size_stops_at_count(self):
        df, calls = self._run("diseases", total=4)
        self.assertEqual(len(df), 4)
        self.assertEqual(calls, [(0, 2), (1, 2)])

    def test_limit_spanning_pages(self):
        for resource in ("diseases", "interactions"):
            with self.subTest(resource=resource):
                df, calls = self._run(resource, total=7, limit=5)
                self.assertEqual(len(df), 5)
                self.assertEqual(calls, [(0, 2), (1, 2), (2, 2)])

    def test_limit_within_one_page_is_single_request(self):
        df, calls = self._run("interactions", total=7, page_size=10, limit=3)
        self.assertEqual(len(df), 3)
        self.assertEqual(calls, [(0, 3)])

    def test_columns_unchanged(self):
        df, _ = self._run("diseases", total=3)
        self.assertEqual(list(df.columns), ["score", "disease.id", "disease.name", "disease.description"])

    def test_json_output_has_all_rows(self):
        result, _ = self._run("interactions", total=5, json=True)
        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 5)

    def test_stops_on_empty_page_without_count(self):
        calls = []

        def fake_http_json(method, url, json=None, **kwargs):
            index = json["variables"]["index"]
            calls.append(index)
            rows = _paged_rows("diseases", index * 2, index * 2 + 2) if index < 2 else []
            return {"data": {"target": {"associatedDiseases": {"rows": rows}}}}

        with (
            patch("gget.gget_opentargets.http_json", side_effect=fake_http_json),
            patch("gget.gget_opentargets.MAX_PAGE_SIZE", 2),
        ):
            df = opentargets("ENSG00000169194", resource="diseases", verbose=False)
        self.assertEqual(len(df), 4)
        self.assertEqual(calls, [0, 1, 2])
