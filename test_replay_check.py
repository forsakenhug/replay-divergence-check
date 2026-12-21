import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


class ReplayTests(unittest.TestCase):
    def run_case(self, left, right, tolerance="0"):
        with TemporaryDirectory() as folder:
            a = Path(folder) / "a.json"
            b = Path(folder) / "b.json"
            a.write_text(json.dumps(left), encoding="utf-8")
            b.write_text(json.dumps(right), encoding="utf-8")
            result = subprocess.run([sys.executable,
                                     str(Path(__file__).with_name("replay_check.py")),
                                     str(a), str(b), "--atol", tolerance],
                                    capture_output=True, text=True)
        return result.returncode, json.loads(result.stdout) if result.stdout else result.stderr

    def test_exact_match(self):
        self.assertEqual(self.run_case([[0.5]], [[0.5]]), (0, {"status": "match", "steps": 1}))

    def test_first_coordinate_at_first_bad_step(self):
        code, result = self.run_case([[0, 0], [0, 1], [0, 2]], [[0, 0], [0, 1.3459], [1, 2]])
        self.assertEqual((code, result["status"], result["step"], result["coordinate"]),
                         (1, "different_value", 2, 1))

    def test_equal_prefix_cannot_hide_missing_steps(self):
        self.assertEqual(self.run_case([[1], [2]], [[1]]),
                         (1, {"status": "different_length", "step": 2, "left": 2, "right": 1}))

    def test_width_mismatch(self):
        self.assertEqual(self.run_case([[1]], [[1, 2]])[1]["status"], "different_width")

    def test_rounding_tolerance_and_default(self):
        self.assertEqual(self.run_case([[1]], [[1.000001]], "0.000002")[0], 0)
        self.assertEqual(self.run_case([[1]], [[1.000001]])[0], 1)

    def test_bad_nan_empty_ragged_and_boolean_inputs(self):
        for invalid in ([[float("nan")]], [], [[1], [1, 2]], [[True]]):
            with self.subTest(invalid=invalid):
                self.assertEqual(self.run_case([[1]], invalid)[0], 2)

    def test_exact_match_does_not_round_large_ints(self):
        self.assertEqual(self.run_case([[2**53]], [[2**53 + 1]])[0], 1)
