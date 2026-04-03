from flask import Blueprint, request, jsonify
from models.time_model import TimeEstimationModel

time_bp = Blueprint('time', __name__)
time_model = TimeEstimationModel()

@time_bp.route('/predict', methods=['POST'])
def predict_time():
    data = request.json
    result = time_model.predict(data)
    return jsonify(result)

@time_bp.route('/blueprint', methods=['POST'])
def analyze_blueprint():
    if 'blueprint' not in request.files:
        return jsonify({'error': 'No blueprint image uploaded'}), 400
    img = request.files['blueprint']
    result = time_model.extract_floor_area_from_blueprint(img.read())
    return jsonify(result)
