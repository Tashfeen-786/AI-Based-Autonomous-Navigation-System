"""Optional classical computer-vision obstacle proposal extraction.

This is image segmentation, not a trained semantic detector: dark connected
regions are proposed as obstacles. No YOLO weights or training are included.
"""
from __future__ import annotations
import base64
import binascii


def analyze_image(data_url: str, threshold: int = 105) -> dict:
    try:
        import cv2
        import numpy as np
    except ImportError as exc:
        raise RuntimeError("Install the optional OpenCV dependency to use Vision Lab.") from exc
    if not isinstance(data_url, str) or "," not in data_url:
        raise ValueError("Upload a valid PNG or JPEG image.")
    header, payload = data_url.split(",", 1)
    if "image/" not in header or len(payload) > 8_000_000:
        raise ValueError("Supported image uploads must be under 6 MB.")
    try:
        raw = base64.b64decode(payload, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError("The image data could not be decoded.") from exc
    image = cv2.imdecode(np.frombuffer(raw, dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("OpenCV could not read this image. Try a PNG or JPEG.")
    height, width = image.shape[:2]
    if width < 2 or height < 2 or width * height > 16_000_000:
        raise ValueError("Image dimensions must be valid and no larger than 16 megapixels.")
    threshold = max(0, min(220, int(threshold)))
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    mask = cv2.inRange(gray, 0, threshold)
    kernel = np.ones((3, 3), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    min_area = max(12, int(width * height * 0.0004))
    detections = []
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        area = int(cv2.contourArea(contour))
        if area < min_area:
            continue
        detections.append({"label": "dark-region obstacle proposal", "confidence": None,
                           "bbox": [int(x), int(y), int(w), int(h)], "area_px": area})
    detections.sort(key=lambda item: (item["bbox"][1], item["bbox"][0]))
    output = image.copy()
    for item in detections:
        x, y, w, h = item["bbox"]
        cv2.rectangle(output, (x, y), (x + w, y + h), (48, 194, 159), 2)
    ok, encoded = cv2.imencode(".jpg", output, [cv2.IMWRITE_JPEG_QUALITY, 84])
    if not ok:
        raise RuntimeError("Could not encode the annotated image.")
    return {"width": width, "height": height, "method": "OpenCV grayscale threshold + morphology + connected contours",
            "detections": detections, "annotated": "data:image/jpeg;base64," + base64.b64encode(encoded).decode("ascii")}
