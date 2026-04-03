from flask import Blueprint, request, jsonify
from models.workload_model import WorkloadBalancer

workload_bp = Blueprint('workload', __name__)
balancer = WorkloadBalancer()

@workload_bp.route('/assign', methods=['POST'])
def assign_workload():
    data = request.json
    employees = data.get('employees', [])
    jobs = data.get('jobs', [])
    method = data.get('method', 'hybrid')
    if not employees or not jobs:
        return jsonify({'error': 'employees and jobs required'}), 400
    result = balancer.assign(employees, jobs, method)
    return jsonify(result)
