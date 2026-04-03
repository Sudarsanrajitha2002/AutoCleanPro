from flask import Blueprint, request, jsonify
from models.cost_model import CostPredictionModel

cost_bp = Blueprint('cost', __name__)
cost_model = CostPredictionModel()

@cost_bp.route('/predict', methods=['POST'])
def predict_cost():
    data = request.json
    required = ['site_type', 'floor_type', 'num_rooms', 'num_bathrooms', 'floor_area_sqm']
    if not all(k in data for k in required):
        return jsonify({'error': f'Missing fields: {required}'}), 400
    result = cost_model.predict(data)
    return jsonify(result)

@cost_bp.route('/train', methods=['POST'])
def train_cost():
    result = cost_model.train()
    return jsonify({'message': 'Training complete', **result})
