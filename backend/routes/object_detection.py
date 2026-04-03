from flask import Blueprint, request, jsonify
from models.detection_model import ObjectDetectionModel

detection_bp = Blueprint('detection', __name__)
detection_model = ObjectDetectionModel()

@detection_bp.route('/analyze', methods=['POST'])
def analyze_image():
    if 'image' not in request.files:
        return jsonify({'error': 'No image uploaded'}), 400
    image = request.files['image']
    result = detection_model.detect(image.read())
    return jsonify(result)

@detection_bp.route('/guide', methods=['GET'])
def care_guide():
    return jsonify(detection_model.get_all_recommendations())
