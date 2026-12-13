import json
import time
import unittest

from gget.gget_seq import seq

# Load dictionary containing arguments and expected results
with open("./tests/fixtures/test_seq.json") as json_file:
    seq_dict = json.load(json_file)

# Sleep time in seconds (wait [sleep_time] seconds between server requests to avoid 502 errors for WB and FB IDs)
sleep_time = 10


# todo convert to json loading once wormbase & flybase IDs are fixed. At that point, the json test framework will need a way to handle the ANY values
class TestSeq(unittest.TestCase):
    maxDiff = None  # temporary: print full cDNA diffs so the isoform fixtures can be regenerated

    def test_seq_gene(self):
        test = "test1"
        expected_result = seq_dict[test]["expected_result"]
        result_to_test = seq(**seq_dict[test]["args"])

        self.assertListEqual(result_to_test, expected_result)

    def test_seq_transcript_gene_WB(self):
        test = "test2"
        expected_result = seq_dict[test]["expected_result"]
        result_to_test = seq(**seq_dict[test]["args"])
        time.sleep(sleep_time)

        self.assertListEqual(result_to_test, expected_result)

    def test_seq_transcript_transcript_WB(self):
        test = "test3"
        expected_result = seq_dict[test]["expected_result"]
        result_to_test = seq(**seq_dict[test]["args"])
        time.sleep(sleep_time)

        self.assertListEqual(result_to_test, expected_result)

    # def test_seq_transcript_gene_WB_iso(self):
    #     test = "test4"
    #     expected_result = seq_dict[test]["expected_result"]
    #     result_to_test = seq(**seq_dict[test]["args"])
    #     time.sleep(sleep_time)

    #     self.assertListEqual(result_to_test, expected_result)

    def test_seq_transcript_gene(self):
        test = "test5"
        expected_result = seq_dict[test]["expected_result"]
        result_to_test = seq(**seq_dict[test]["args"])

        self.assertListEqual(result_to_test, expected_result)

    def test_seq_transcript(self):
        test = "test6"
        expected_result = seq_dict[test]["expected_result"]
        result_to_test = seq(**seq_dict[test]["args"])

        self.assertListEqual(result_to_test, expected_result)

    def test_seq_gene_iso(self):
        test = "test7"
        expected_result = seq_dict[test]["expected_result"]
        result_to_test = seq(**seq_dict[test]["args"])

        self.assertListEqual(result_to_test, expected_result)

    def test_seq_gene_transcript_iso(self):
        test = "test8"
        expected_result = seq_dict[test]["expected_result"]
        result_to_test = seq(**seq_dict[test]["args"])

        self.assertListEqual(result_to_test, expected_result)

    def test_seq_transcript_gene_iso(self):
        test = "test9"
        expected_result = seq_dict[test]["expected_result"]
        result_to_test = seq(**seq_dict[test]["args"])

        self.assertListEqual(result_to_test, expected_result)

    def test_seq_transcript_transcript_iso(self):
        test = "test10"
        expected_result = seq_dict[test]["expected_result"]
        result_to_test = seq(**seq_dict[test]["args"])

        self.assertListEqual(result_to_test, expected_result)

    def test_seq_missing_uniprot_gene_name(self):
        test = "test11"
        expected_result = seq_dict[test]["expected_result"]
        result_to_test = seq(**seq_dict[test]["args"])

        self.assertListEqual(result_to_test, expected_result)


class TestSeqTranscriptType(unittest.TestCase):
    """Network-free tests: transcripts are fetched as spliced cDNA, genes as genomic sequence (issue #187)."""

    def test_is_transcript_id(self):
        from gget.gget_seq import _is_transcript_id

        for transcript_id in ["ENST00000392653", "ENSMUST00000000001", "ENST00000392653.2", "FBtr0070000"]:
            self.assertTrue(_is_transcript_id(transcript_id), transcript_id)
        for other_id in ["ENSG00000241794", "ENSMUSG00000000001", "ENSP00000354587", "WBGene00043981", "T14E8.4.1"]:
            self.assertFalse(_is_transcript_id(other_id), other_id)

    def test_transcripts_request_cdna_and_keep_input_order(self):
        from unittest.mock import patch

        def fake_post_query(server, endpoint, query):
            if query.get("type") == "cdna":
                return [{"query": i, "id": i, "desc": None, "seq": "AUG"} for i in query["ids"]]
            return [{"query": i, "id": i, "desc": "chromosome:X", "seq": "GENOMIC"} for i in query["ids"]]

        with patch("gget.gget_seq.post_query", side_effect=fake_post_query) as mock_post:
            result = seq(["ENST00000392653", "ENSG00000241794"], verbose=False)

        queries = [call.args[2] for call in mock_post.call_args_list]
        self.assertIn({"ids": ["ENSG00000241794"]}, queries)
        self.assertIn({"ids": ["ENST00000392653"], "type": "cdna"}, queries)
        self.assertEqual(
            result,
            [">ENST00000392653", "AUG", ">ENSG00000241794 chromosome:X", "GENOMIC"],
        )
