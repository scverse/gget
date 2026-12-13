import json
import math
import os
import subprocess
import sys
import unittest

import pandas as pd
from gget.gget_diamond import diamond

from .from_json import do_call, from_json

# Load dictionary containing arguments and expected results
with open("./tests/fixtures/test_diamond.json") as json_file:
    diamond_dict = json.load(json_file)


def _assert_close(test_case: unittest.TestCase, actual, expected, path="result"):
    """Compare nested lists exactly, except floats, which are compared with a relative tolerance.

    DIAMOND reports e-values as text (e.g. '3.84e-52'); depending on the pandas version, parsing
    can yield 3.84e-52 or 3.8399999999999994e-52, so exact float equality is not meaningful.
    """
    if isinstance(expected, float) or isinstance(actual, float):
        test_case.assertTrue(
            isinstance(actual, (int, float)) and math.isclose(actual, expected, rel_tol=1e-9, abs_tol=0.0),
            f"{path}: {actual!r} != {expected!r}",
        )
    elif isinstance(expected, list) and isinstance(actual, list):
        test_case.assertEqual(len(actual), len(expected), f"{path}: lengths differ\n{actual!r}\n!=\n{expected!r}")
        for i, (a, e) in enumerate(zip(actual, expected, strict=True)):
            _assert_close(test_case, a, e, f"{path}[{i}]")
    else:
        test_case.assertEqual(actual, expected, path)


def _assert_equal_float_tolerant(name, td, func):
    def assert_equal_float_tolerant(self: unittest.TestCase):
        expected_result = td[name]["expected_result"]
        result_to_test = do_call(func, td[name]["args"])
        if isinstance(result_to_test, pd.DataFrame):
            result_to_test = result_to_test.dropna(axis=1).values.tolist()
        _assert_close(self, result_to_test, expected_result)

    return assert_equal_float_tolerant


class TestDiamond(
    unittest.TestCase,
    metaclass=from_json(diamond_dict, diamond, {"assert_equal_float_tolerant": _assert_equal_float_tolerant}),
):
    pass  # all tests are loaded from JSON


class TestDiamondStdout(unittest.TestCase):
    def test_cli_json_output_is_valid_json(self):
        """`gget diamond` (JSON is the default output) must print only JSON to standard output.

        The DIAMOND version check used to let the binary's version line
        (e.g. 'diamond version 2.1.8') through to standard output, so piping
        the results into another tool got invalid JSON.
        """
        repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        env = dict(os.environ)
        env["PYTHONPATH"] = repo_root + os.pathsep + env.get("PYTHONPATH", "")
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "gget",
                "diamond",
                "GGETISAWESQME",
                "-ref",
                "GGETISAWESQMEELVISISALIVE",
            ],
            capture_output=True,
            text=True,
            cwd=repo_root,
            env=env,
            check=True,
        )
        self.assertNotIn("diamond version", result.stdout)
        results = json.loads(result.stdout)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["query_accession"], "Seq0")
