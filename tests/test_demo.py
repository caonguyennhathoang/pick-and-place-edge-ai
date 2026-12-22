import contextlib
import io
import json
import math
from pathlib import Path
import unittest

from demo import forward_kinematics, inverse_kinematics, main, map_pixel, run_demo

GEOMETRY = (110.0, 165.5, 117.65, 0.0)
SCENE = Path(__file__).resolve().parents[1] / "examples" / "scene.json"


class ProjectionTests(unittest.TestCase):
    def test_perspective_division(self):
        matrix = ((2, 0, 0), (0, 2, 0), (0.1, 0, 1))
        self.assertEqual(map_pixel(matrix, 10, 4), (10, 4))

    def test_projection_at_infinity(self):
        matrix = ((1, 0, 0), (0, 1, 0), (1, 0, -10))
        with self.assertRaisesRegex(ValueError, "finite intersection"):
            map_pixel(matrix, 10, 4)


class KinematicsTests(unittest.TestCase):
    def test_both_elbow_branches_reach_target(self):
        for target in ((140, 43, 20), (80, -60, 155)):
            with self.subTest(target=target):
                solutions = inverse_kinematics(target, GEOMETRY)
                self.assertEqual(len(solutions), 2)
                self.assertGreater(solutions[0][2], 0)
                self.assertLess(solutions[1][2], 0)
                for angles in solutions:
                    self.assertLess(math.dist(forward_kinematics(angles, GEOMETRY), target), 1e-9)

    def test_fully_extended_has_one_solution(self):
        self.assertEqual(inverse_kinematics((275.5, 0, 117.65), GEOMETRY), [(0.0, 0.0, 0.0)])

    def test_unreachable_target(self):
        with self.assertRaisesRegex(ValueError, "outside"):
            inverse_kinematics((400, 0, 20), GEOMETRY)

    def test_undefined_base_angle(self):
        with self.assertRaisesRegex(ValueError, "base axis"):
            inverse_kinematics((0, 0, 20), GEOMETRY)


class DemoTests(unittest.TestCase):
    def test_missing_class(self):
        data = json.loads(SCENE.read_text(encoding="utf-8"))
        data["confidence_threshold"] = 0.9
        with self.assertRaisesRegex(ValueError, "No eligible detection"):
            run_demo(data, "cylinder")

    def test_cli_output(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            main([str(SCENE), "--class", "cylinder"])
        result = json.loads(output.getvalue())
        self.assertEqual(result["mode"], "offline")
        self.assertEqual(result["confidence"], 0.86)
        self.assertEqual(result["target_mm"], [140, 43, 20])
        self.assertTrue(all(s["fk_residual_mm"] == 0 for s in result["solutions"]))


if __name__ == "__main__":
    unittest.main()
