#!/usr/bin/env python3
import json
import math
import os
import sys
import tempfile
from typing import Any, Dict, List

import cv2
import ezdxf
import numpy as np


def load_payload() -> Dict[str, Any]:
    return json.load(sys.stdin)


def decode_image(image_b64: str) -> np.ndarray:
    data = np.frombuffer(__import__("base64").b64decode(image_b64), dtype=np.uint8)
    img = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if img is None:
      raise ValueError("Unable to decode image")
    return img


def detect_circles(img: np.ndarray) -> List[Dict[str, Any]]:
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (9, 9), 2)
    circles = cv2.HoughCircles(
        gray,
        cv2.HOUGH_GRADIENT,
        dp=1.2,
        minDist=max(20, gray.shape[1] // 12),
        param1=100,
        param2=20,
        minRadius=8,
        maxRadius=max(20, min(gray.shape[:2]) // 4),
    )

    hole_candidates: List[Dict[str, Any]] = []
    if circles is not None:
        circles = np.round(circles[0, :]).astype(int)
        for idx, (x, y, r) in enumerate(circles[:24], start=1):
            hole_candidates.append(
                {
                    "id": f"hole-{idx}",
                    "x_px": int(x),
                    "y_px": int(y),
                    "radius_px": int(r),
                    "confidence": round(max(0.55, min(0.97, 0.78 + (r / 500))), 2),
                }
            )

    if hole_candidates:
        return hole_candidates

    # Fallback contour-based detection if Hough misses everything.
    edges = cv2.Canny(gray, 50, 150)
    contours, _ = cv2.findContours(edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    for contour in contours:
        area = cv2.contourArea(contour)
        if area < 200:
            continue
        perimeter = cv2.arcLength(contour, True)
        if perimeter <= 0:
            continue
        circularity = 4 * math.pi * area / (perimeter * perimeter)
        if circularity < 0.72:
            continue
        (x, y), radius = cv2.minEnclosingCircle(contour)
        hole_candidates.append(
            {
                "id": f"hole-{len(hole_candidates) + 1}",
                "x_px": int(round(x)),
                "y_px": int(round(y)),
                "radius_px": int(round(radius)),
                "confidence": round(min(0.9, max(0.6, circularity)), 2),
            }
        )
        if len(hole_candidates) >= 24:
            break
    return hole_candidates


def make_dxf(holes: List[Dict[str, Any]], units: str) -> str:
    doc = ezdxf.new(dxfversion="R2010")
    msp = doc.modelspace()
    try:
        doc.layers.add("HOLES")
    except Exception:
        pass
    for hole in holes:
        msp.add_circle((hole["cx"], hole["cy"]), hole["diameter"] / 2.0, dxfattribs={"layer": "HOLES"})
    fd, path = tempfile.mkstemp(prefix="photo_to_dxf_", suffix=".dxf")
    os.close(fd)
    doc.saveas(path)
    return path


def main() -> None:
    payload = load_payload()
    image_b64 = payload.get("image")
    calibration = payload.get("calibration") or {}
    known_distance = float(calibration.get("knownDistance") or 0)
    units = calibration.get("units") or "in"
    points = calibration.get("points") or []

    if not image_b64 or known_distance <= 0 or len(points) != 2:
        raise ValueError("Missing image or manual calibration points")

    img = decode_image(image_b64)
    circles = detect_circles(img)

    p1, p2 = points
    dx = float(p2["x"]) - float(p1["x"])
    dy = float(p2["y"]) - float(p1["y"])
    pixel_distance = math.hypot(dx, dy)
    if pixel_distance <= 0:
        raise ValueError("Calibration points must not overlap")
    pixels_per_unit = pixel_distance / known_distance

    holes: List[Dict[str, Any]] = []
    for idx, circle in enumerate(circles, start=1):
        cx = circle["x_px"] / pixels_per_unit
        cy = circle["y_px"] / pixels_per_unit
        diameter = (circle["radius_px"] * 2) / pixels_per_unit
        holes.append(
            {
                "id": circle["id"],
                "cx": round(cx, 4),
                "cy": round(cy, 4),
                "diameter": round(diameter, 4),
                "confidence": circle["confidence"],
                "accepted": True,
                "source": "auto",
            }
        )

    holes.sort(key=lambda h: (h["cy"], h["cx"]))
    for idx, hole in enumerate(holes, start=1):
        hole["id"] = f"hole-{idx}"

    dxf_path = make_dxf(holes, units)

    result = {
        "success": True,
        "message": f"Detected {len(holes)} hole(s) using the Milestone 1 OpenCV pipeline.",
        "calibration": {
            "knownDistance": known_distance,
            "units": units,
            "pixelsPerUnit": round(pixels_per_unit, 4),
        },
        "holes": holes,
        "dxfPath": dxf_path,
        "nextStep": "Review the detected holes, then wire overlay editing + perimeter extraction.",
    }
    json.dump(result, sys.stdout)


if __name__ == "__main__":
    main()
