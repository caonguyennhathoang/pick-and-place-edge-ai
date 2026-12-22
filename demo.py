"""Offline illustration of the pick-and-place project's geometric pipeline."""

import argparse
import json
import math
from pathlib import Path

OBJECT_CLASSES = ("square", "cylinder", "triangle")
BASE_AXIS_EPSILON = 1e-9


def map_pixel(matrix, u, v):
    """Project an undistorted pixel to a fixed plane in the robot frame."""
    if len(matrix) != 3 or any(len(row) != 3 for row in matrix):
        raise ValueError("pixel_to_robot_plane must be a 3 × 3 matrix")
    x, y, scale = (
        row[0] * u + row[1] * v + row[2] for row in matrix
    )
    if not all(math.isfinite(value) for value in (x, y, scale)):
        raise ValueError("Projection requires finite values")
    scale_magnitude = sum(abs(a * b) for a, b in zip(matrix[2], (u, v, 1)))
    if abs(scale) <= BASE_AXIS_EPSILON * scale_magnitude:
        raise ValueError("Pixel projection has no finite intersection with the plane")
    return x / scale, y / scale


def forward_kinematics(joints_rad, geometry):
    """Return the tool-center position from base, shoulder and elbow angles."""
    q1, q2, q3 = joints_rad
    upper, distal, height, offset = geometry
    radius = offset + upper * math.cos(q2) + distal * math.cos(q2 + q3)
    return (
        radius * math.cos(q1),
        radius * math.sin(q1),
        height + upper * math.sin(q2) + distal * math.sin(q2 + q3),
    )


def inverse_kinematics(target_mm, geometry):
    """Return the geometric elbow branches for a forward-facing radial arm."""
    x, y, z = target_mm
    upper, distal, height, offset = geometry
    if not all(math.isfinite(value) for value in (*target_mm, *geometry)):
        raise ValueError("Target and geometry must be finite")
    if min(upper, distal) <= 0:
        raise ValueError("Link lengths must be positive")
    radius = math.hypot(x, y)
    if radius <= BASE_AXIS_EPSILON:
        raise ValueError("Base angle is undefined on the base axis")
    radial = radius - offset
    vertical = z - height
    cosine = (radial**2 + vertical**2 - upper**2 - distal**2) / (2 * upper * distal)
    if abs(cosine) > 1.0 + 1e-12:
        raise ValueError("Target is outside the geometric reach of the arm")
    elbow = math.acos(max(-1.0, min(1.0, cosine)))
    yaw = math.atan2(y, x)
    branches = (elbow,) if abs(math.sin(elbow)) < 1e-12 else (elbow, -elbow)
    return [
        (yaw, math.atan2(vertical, radial) - math.atan2(
            distal * math.sin(q3), upper + distal * math.cos(q3)
        ), q3)
        for q3 in branches
    ]


def run_demo(scenario, requested_class):
    candidates = [
        d for d in scenario["detections"]
        if d["class"] == requested_class
        and scenario["confidence_threshold"] <= d["confidence"] <= 1
    ]
    if not candidates:
        raise ValueError(f"No eligible detection for {requested_class!r}")
    selected = max(candidates, key=lambda d: d["confidence"])
    x1, y1, x2, y2 = selected["bbox_xyxy_px"]
    if not all(math.isfinite(v) for v in (x1, y1, x2, y2)) or x2 <= x1 or y2 <= y1:
        raise ValueError("Detection box must have finite coordinates and positive area")
    u, v = (x1 + x2) / 2, (y1 + y2) / 2
    x, y = map_pixel(scenario["pixel_to_robot_plane"], u, v)
    target = (x, y, scenario["working_plane_z_mm"])
    arm = scenario["geometry_mm"]
    geometry = (
        arm["shoulder_to_elbow"],
        arm["elbow_to_wrist"] + arm["wrist_to_tcp"],
        arm["shoulder_height"],
        arm["shoulder_offset"],
    )
    solutions = inverse_kinematics(target, geometry)
    return {
        "mode": "offline",
        "class": requested_class,
        "confidence": selected["confidence"],
        "center_px": [u, v],
        "target_mm": [round(value, 6) for value in target],
        "solutions": [
            {
                "base_shoulder_elbow_deg": [round(math.degrees(angle), 6) for angle in angles],
                "fk_residual_mm": round(math.dist(target, forward_kinematics(angles, geometry)), 9),
            }
            for angles in solutions
        ],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenario", type=Path, help="JSON example containing precomputed detections")
    parser.add_argument("--class", dest="requested_class", choices=OBJECT_CLASSES, default="cylinder")
    args = parser.parse_args(argv)
    try:
        scenario = json.loads(args.scenario.read_text(encoding="utf-8"))
        result = run_demo(scenario, args.requested_class)
    except (OSError, KeyError, TypeError, ArithmeticError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
