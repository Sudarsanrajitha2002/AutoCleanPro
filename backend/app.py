from flask import Flask
from flask_cors import CORS
from routes.cost_prediction import cost_bp
from routes.object_detection import detection_bp
from routes.time_estimation import time_bp
from routes.workload_balancing import workload_bp

app = Flask(__name__)
CORS(app)

app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

# Register blueprints
app.register_blueprint(cost_bp, url_prefix='/api/cost')
app.register_blueprint(detection_bp, url_prefix='/api/detection')
app.register_blueprint(time_bp, url_prefix='/api/time')
app.register_blueprint(workload_bp, url_prefix='/api/workload')

@app.route('/api/health')
def health():
    return {'status': 'ok', 'message': 'AutoCleanPro API running'}

if __name__ == '__main__':
    app.run(debug=True, port=5000)
