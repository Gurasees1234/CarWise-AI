from huggingface_hub import hf_hub_download
from ultralytics import YOLO

REPO_ID = "shanexf/car-damage-yolo11m-ft"
WEIGHTS_FILE = "damage_best.pt"

weights_path = hf_hub_download(repo_id=REPO_ID, filename=WEIGHTS_FILE)
model = YOLO(weights_path)


def detect_damage(image, confidence=0.25):
    results = model.predict(source=image, conf=confidence, verbose=False)
    result = results[0]

    annotated_bgr = result.plot()
    annotated_rgb = annotated_bgr[:, :, ::-1]

    detections = []
    damage_counts = {}

    for box in result.boxes:
        class_id = int(box.cls[0])
        damage_name = model.names[class_id]
        score = round(float(box.conf[0]) * 100, 2)
        coords = box.xyxy[0].tolist()

        detections.append({
            "damage": damage_name,
            "confidence": score,
            "bounding_box": coords
        })

        if damage_name in damage_counts:
            damage_counts[damage_name] += 1
        else:
            damage_counts[damage_name] = 1

    return {
        "annotated_image": annotated_rgb,
        "detections": detections,
        "damage_counts": damage_counts,
        "total_damages": len(detections)
    }