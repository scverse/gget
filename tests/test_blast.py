import json
import os
import unittest

import pytest
from gget.gget_blast import blast

from .from_json import from_json

# Load dictionary containing arguments and expected results
with open("./tests/fixtures/test_blast.json") as json_file:
    blast_dict = json.load(json_file)

# test_blast_nt submits a live search to NCBI's web BLAST queue, and gget.blast polls every
# 61 s until the job finishes. When the queue is backed up this has taken over 2.5 h,
# pushing the CI job toward GitHub's 6 h limit. Fail after 20 min instead (pytest-timeout).
pytestmark = pytest.mark.timeout(20 * 60)

# Since late October 2026 the NCBI queue has not returned within those 20 min on any CI run, so the
# live search is skipped by default. Set GGET_TEST_LIVE_BLAST=1 to run it.
if not os.environ.get("GGET_TEST_LIVE_BLAST"):
    blast_dict["test_blast_nt"] = {
        **blast_dict["test_blast_nt"],
        "type": "skip",
        "reason": "Live NCBI BLAST search skipped (set GGET_TEST_LIVE_BLAST=1 to run it).",
    }


class TestBlast(unittest.TestCase, metaclass=from_json(blast_dict, blast)):
    pass  # all tests are loaded from json


class TestBlastEntrezQuery(unittest.TestCase):
    def _run_blast_capture_put(self, **kwargs):
        from io import BytesIO
        from unittest.mock import patch
        from urllib.parse import parse_qs

        captured = {}

        def fake_urlopen(req, *args, **kwargs):
            if "Put" in req.data.decode():
                captured.update(parse_qs(req.data.decode()))
                return BytesIO(b"RID = FAKE\nRTOE = 1\n")
            return BytesIO(b"Status=FAILED\n")

        with (
            patch("gget.gget_blast.urlopen", side_effect=fake_urlopen),
            patch("gget.gget_blast.parse_blast_ref_page", return_value=("FAKE", 0)),
            patch("gget.gget_blast.time.sleep"),
        ):
            blast("ATGCTAGCTAGCTAGC", verbose=False, **kwargs)
        return captured

    def test_entrez_query_omitted_by_default(self):
        put_params = self._run_blast_capture_put()
        self.assertNotIn("ENTREZ_QUERY", put_params)

    def test_entrez_query_forwarded_to_ncbi(self):
        put_params = self._run_blast_capture_put(entrez_query="txid9606[ORGN]")
        self.assertEqual(put_params.get("ENTREZ_QUERY"), ["txid9606[ORGN]"])

    def test_cli_entrez_query_forwarded_to_blast(self):
        import sys
        from unittest.mock import patch

        from gget.main import main

        argv = ["gget", "blast", "ATGCTAGCTAGCTAGC", "--entrez_query", "txid9606[ORGN]"]
        with (
            patch.object(sys, "argv", argv),
            patch("gget.main.blast", return_value=None) as mock_blast,
        ):
            main()
        mock_blast.assert_called_once()
        self.assertEqual(mock_blast.call_args.kwargs["entrez_query"], "txid9606[ORGN]")
