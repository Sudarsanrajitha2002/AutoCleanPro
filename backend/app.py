from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Employee matching endpoint
@app.route('/api/employees', methods=['GET'])
def get_employees():
    employees = [
        {'id': 1, 'name': 'John Doe', 'experience': 5, 'rating': 4.8},
        {'id': 2, 'name': 'Jane Smith', 'experience': 3, 'rating': 4.6},
        {'id': 3, 'name': 'Mike Wilson', 'experience': 7, 'rating': 4.9}
    ]
    return jsonify(employees)

@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    tasks = [
        {'id': 1, 'type': 'residential', 'status': 'pending', 'location': 'Downtown'},
        {'id': 2, 'type': 'commercial', 'status': 'assigned', 'location': 'Uptown'}
    ]
    return jsonify(tasks)

@app.route('/api/match', methods=['POST'])
def match_task():
    data = request.json
    result = {
        'matched_employee': 'John Doe',
        'confidence': 0.95,
        'reason': 'Best experience match'
    }
    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
