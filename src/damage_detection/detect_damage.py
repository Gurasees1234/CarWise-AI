import cv2
import numpy as np
from huggingface_hub import hf_hub_download
from PIL import Image
from ultralytics import YOLO

REPO_ID = "shanexf/car-damage-yolo11m-ft"
WEIGHTS_FILE = "damage_best.pt"

damage_model = None

def load_damage_model():
    global damage_model

    if damage_model is None:
        weights_path = hf_hub_download(repo_id=REPO_ID, filename=WEIGHTS_FILE)
        damage_model = YOLO(weights_path)

    return damage_model


def detect_damage(image, confidence=0.25):
    model = load_damage_model()

    if isinstance(image, Image.Image):
        rgb_image = np.array(image.convert("RGB"))
        bgr_image = cv2.cvtColor(rgb_image, cv2.COLOR_RGB2BGR)
    elif isinstance(image, str):
        bgr_image = cv2.imread(image)
        if bgr_image is None:
            raise ValueError("Could not read the image from the given path.")
    elif isinstance(image, np.ndarray):
        bgr_image = image
    else:
        raise TypeError("Image must be a PIL Image, file path, or NumPy array.")

    results = model.predict(source=bgr_image, conf=confidence, verbose=False)
    first_result = results[0]

    annotated_bgr = first_result.plot()
    annotated_rgb = cv2.cvtColor(annotated_bgr, cv2.COLOR_BGR2RGB)

    detections = []
    damage_counts = {}

    for box in first_result.boxes:
        class_id = int(box.cls[0])
        damage_name = model.names[class_id]
        score = round(float(box.conf[0]) * 100, 2)

        raw_coords = box.xyxy[0].tolist()
        clean_coords = []
        for value in raw_coords:
            clean_coords.append(round(value, 2))

        detections.append({
            "damage": damage_name,
            "confidence": score,
            "bounding_box": clean_coords
        })

        if damage_name in damage_counts:
            damage_counts[damage_name] = damage_counts[damage_name] + 1
        else:
            damage_counts[damage_name] = 1

    return {
        "annotated_image": annotated_rgb,
        "detections": detections,
        "damage_counts": damage_counts,
        "total_damages": len(detections)
    }