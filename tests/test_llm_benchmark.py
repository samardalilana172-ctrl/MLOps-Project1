import unittest
from unittest.mock import patch

from scripts import benchmark_llm


class BenchmarkTests(unittest.TestCase):
    def test_cases_cover_both_languages(self):
        languages = [case[0] for case in benchmark_llm.CASES]
        self.assertEqual(languages.count("en"), languages.count("ar"))
        self.assertGreater(languages.count("ar"), 0)

    @patch("scripts.benchmark_llm.request")
    def test_chat_uses_real_token_counts(self, request):
        request.return_value = {
            "message": {"content": "OK"},
            "eval_count": 20,
            "eval_duration": 2_000_000_000,
        }
        result = benchmark_llm.chat("http://localhost:11435", "test", "Hello", 60)
        self.assertEqual(result["answer"], "OK")
        self.assertEqual(result["output_tokens"], 20)
        self.assertEqual(result["tokens_per_second"], 10.0)
        self.assertFalse(request.call_args.args[2]["stream"])

    @patch("scripts.benchmark_llm.request")
    def test_missing_duration_is_not_a_measured_speed(self, request):
        request.return_value = {"message": {"content": "OK"}}
        result = benchmark_llm.chat("http://localhost:11435", "test", "Hello", 60)
        self.assertIsNone(result["tokens_per_second"])


if __name__ == "__main__":
    unittest.main()
