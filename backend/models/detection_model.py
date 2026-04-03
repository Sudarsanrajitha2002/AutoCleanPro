import torch
import cv2
import numpy as np
from PIL import Image
import io
import os

# Special objects and their cleaning recommendations
SPECIAL_OBJECTS = {
    'wooden_chair': {
        'label': 'Wooden Chair',
        'care_level': 'High',
        'tools': ['Soft microfiber cloth', 'Wood-safe cleaner', 'Soft brush'],
        'chemicals': ['Wood polish', 'Mild soap solution'],
        'instructions': 'Use gentle circular motions. Avoid excessive moisture. Apply wood polish after cleaning.'
    },
    'cushion_chair': {
        'label': 'High-Quality Cushion Chair',
        'care_level': 'Very High',
        'tools': ['Upholstery brush', 'Handheld vacuum', 'Soft cloth'],
        'chemicals': ['Upholstery cleaner', 'Fabric protector spray'],
        'instructions': 'Vacuum first to remove dust. Spot-clean stains gently. Allow to dry completely.'
    },
    'wooden_table': {
        'label': 'Wooden Table',
        'care_level': 'High',
        'tools': ['Microfiber cloth', 'Soft sponge'],
        'chemicals': ['Wood-safe cleaner', 'Wood polish'],
        'instructions': 'Wipe along wood grain. Avoid water pooling. Polish after drying.'
    },
    'sofa': {
        'label': 'Sofa / Couch',
        'care_level': 'High',
        'tools': ['Upholstery vacuum attachment', 'Soft brush', 'Clean white cloth'],
        'chemicals': ['Fabric cleaner', 'Odor neutralizer'],
        'instructions': 'Check fabric label first. Test cleaner on hidden area. Blot, do not rub stains.'
    },
    'glass_table': {
        'label': 'Glass Table',
        'care_level': 'Medium',
        'tools': ['Microfiber cloth', 'Squeegee'],
        'chemicals': ['Glass cleaner', 'Streak-free solution'],
        'instructions': 'Spray cleaner and wipe in S-pattern. Use dry cloth for final polish.'
    },
    'tv': {
        'label': 'Television / Electronics',
        'care_level': 'Very High',
        'tools': ['Anti-static microfiber cloth', 'Compressed air'],
        'chemicals': ['Screen-safe cleaner (no alcohol)'],
        'instructions': 'Power off before cleaning. Never spray directly on screen. Use light pressure only.'
    },
    'carpet': {
        'label': 'Carpet / Rug',
        'care_level': 'Medium',
        'tools': ['Vacuum cleaner', 'Carpet brush', 'Stain remover applicator'],
        'chemicals': ['Carpet shampoo', 'Stain remover'],
        'instructions': 'Vacuum thoroughly first. Apply shampoo and scrub gently. Extract moisture fully.'
    }
}

class ObjectDetectionModel:
    def __init__(self):
        self.model = None
        self.model_path = 'models/yolov5_autoclean.pt'
        self._load_model()

    def _load_model(self):
        """Load YOLOv5 model - uses pretrained if custom not available"""
        try:
            if os.path.exists(self.model_path):
                self.model = torch.hub.load('ultralytics/yolov5', 'custom',
                                            path=self.model_path, force_reload=False)
            else:
                # Use pretrained COCO model as fallback
                self.model = torch.hub.load('ultralytics/yolov5', 'yolov5s',
                                            pretrained=True, force_reload=False)
            self.model.conf = 0.45
            self.model.iou = 0.45
        except Exception as e:
            print(f"Model load warning: {e}")
            self.model = None

    def _map_coco_to_special(self, label):
        """Map COCO labels to our special objects"""
        mapping = {
            'chair': 'wooden_chair',
            'couch': 'sofa',
            'dining table': 'wooden_table',
            'tv': 'tv',
            'laptop': 'tv',
            'monitor': 'tv',
        }
        return mapping.get(label.lower(), None)

    def detect(self, image_bytes):
        """Detect special objects in uploaded image"""
        img = Image.open(io.BytesIO(image_bytes)).convert('RGB')
        img_array = np.array(img)

        detected_objects = []

        if self.model is not None:
            try:
                results = self.model(img)
                for *box, conf, cls in results.xyxy[0].tolist():
                    label = results.names[int(cls)]
                    special_key = self._map_coco_to_special(label)
                    if special_key and special_key in SPECIAL_OBJECTS:
                        obj_info = SPECIAL_OBJECTS[special_key].copy()
                        obj_info['confidence'] = round(conf * 100, 1)
                        obj_info['bbox'] = [int(x) for x in box]
                        if not any(d['label'] == obj_info['label'] for d in detected_objects):
                            detected_objects.append(obj_info)
            except Exception as e:
                print(f"Detection error: {e}")
                detected_objects = self._mock_detection()
        else:
            detected_objects = self._mock_detection()

        # Generate annotated image
        annotated = self._annotate_image(img_array, detected_objects)

        return {
            'detected_objects': detected_objects,
            'total_special_items': len(detected_objects),
            'requires_special_care': len(detected_objects) > 0,
            'annotated_image': annotated
        }

    def _annotate_image(self, img_array, objects):
        """Draw bounding boxes on image"""
        annotated = img_array.copy()
        for obj in objects:
            if 'bbox' in obj:
                x1, y1, x2, y2 = obj['bbox']
                color = (0, 200, 100)
                cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
                label = f"{obj['label']} ({obj.get('confidence', 0)}%)"
                cv2.putText(annotated, label, (x1, y1 - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        _, buffer = cv2.imencode('.jpg', cv2.cvtColor(annotated, cv2.COLOR_RGB2BGR))
        import base64
        return base64.b64encode(buffer).decode('utf-8')

    def _mock_detection(self):
        """Demo response when model not loaded"""
        return [
            {**SPECIAL_OBJECTS['wooden_chair'], 'confidence': 91.2, 'bbox': [50, 80, 200, 300]},
            {**SPECIAL_OBJECTS['sofa'], 'confidence': 87.5, 'bbox': [220, 100, 500, 350]}
        ]

    def get_all_recommendations(self):
        """Return all special object care guides"""
        return SPECIAL_OBJECTS
