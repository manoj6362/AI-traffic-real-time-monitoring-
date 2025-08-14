from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
import os
from datetime import datetime
from models import db, User, Dataset, DatasetFeature, AnalysisResult

app = Flask(__name__)
CORS(app)

# Configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-here')
# Use absolute path for database to avoid issues
db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instance', 'traffic.db')
os.makedirs(os.path.dirname(db_path), exist_ok=True)
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY', 'jwt-secret-key-here')

# Initialize extensions
db.init_app(app)
jwt = JWTManager(app)

# Create tables
with app.app_context():
    db.create_all()
    
    # Add sample datasets if they don't exist
    sample_datasets = [
        {
            'name': 'Sample Traffic Dataset',
            'type': 'image',
            'source': 'custom',
            'sample_count': 100,
            'description': 'Sample dataset for testing'
        },
        {
            'name': 'Demo Flow Data',
            'type': 'tabular',
            'source': 'custom',
            'sample_count': 1000,
            'description': 'Demo traffic flow data'
        }
    ]

    for dataset_data in sample_datasets:
        if not Dataset.query.filter_by(name=dataset_data['name']).first():
            dataset = Dataset(**dataset_data)
            db.session.add(dataset)
    
    db.session.commit()

# Register blueprints AFTER db/models are defined to avoid circular imports
from kaggle_integration import kaggle_bp
from dashboard import dashboard_bp
app.register_blueprint(kaggle_bp, url_prefix='/api/kaggle')
app.register_blueprint(dashboard_bp, url_prefix='/api/dashboard')

# Routes
@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    
    # Validate input
    if not data or 'username' not in data or 'password' not in data:
        return jsonify({'error': 'Username and password are required'}), 400
    
    username = data['username'].strip()
    password = data['password']
    
    if not username or len(username) < 3:
        return jsonify({'error': 'Username must be at least 3 characters long'}), 400
    
    if len(password) < 6:
        return jsonify({'error': 'Password must be at least 6 characters long'}), 400
    
    if User.query.filter_by(username=username).first():
        return jsonify({'error': 'Username already exists'}), 400
        
    hashed_password = generate_password_hash(password)
    new_user = User(username=username, password=hashed_password)
    
    try:
        db.session.add(new_user)
        db.session.commit()
        return jsonify({'message': 'User created successfully'}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create user. Please try again.'}), 500

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    
    # Validate input
    if not data or 'username' not in data or 'password' not in data:
        return jsonify({'error': 'Username and password are required'}), 400
    
    username = data['username'].strip()
    password = data['password']
    
    if not username or not password:
        return jsonify({'error': 'Username and password are required'}), 400
    
    user = User.query.filter_by(username=username).first()
    
    if user and check_password_hash(user.password, password):
        access_token = create_access_token(identity=user.id)
        return jsonify({
            'access_token': access_token,
            'is_admin': user.is_admin
        })
    
    return jsonify({'error': 'Invalid username or password'}), 401

@app.route('/api/protected', methods=['GET'])
@jwt_required()
def protected():
    current_user_id = get_jwt_identity()
    return jsonify({'message': f'Protected route, user id: {current_user_id}'}), 200

@app.route('/api/user', methods=['GET'])
@jwt_required()
def get_user():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    if user:
        return jsonify({
            'id': user.id,
            'username': user.username,
            'is_admin': user.is_admin
        })
    return jsonify({'error': 'User not found'}), 404

@app.route('/api/datasets', methods=['GET'])
def get_datasets():
    datasets = Dataset.query.all()
    return jsonify([{
        'id': d.id,
        'name': d.name,
        'type': d.type,
        'source': d.source,
        'sample_count': d.sample_count,
        'description': d.description
    } for d in datasets])

@app.route('/api/datasets/<int:feature_id>', methods=['GET'])
def get_feature_datasets(feature_id):
    feature_datasets = Dataset.query.join(DatasetFeature).filter(
        DatasetFeature.feature_id == feature_id,
        DatasetFeature.status == 'active'
    ).all()
    return jsonify([{
        'id': d.id,
        'name': d.name,
        'type': d.type,
        'sample_count': d.sample_count
    } for d in feature_datasets])

@app.route('/api/datasets', methods=['POST'])
def create_dataset():
    data = request.get_json()
    try:
        dataset = Dataset(
            name=data['name'],
            type=data['type'],
            source='custom',
            sample_count=data.get('sample_count', 0),
            description=data.get('description', '')
        )
        db.session.add(dataset)
        # Ensure dataset.id is available before creating relation
        db.session.flush()

        if 'feature_id' in data:
            feature_dataset = DatasetFeature(
                dataset_id=dataset.id,
                feature_id=data['feature_id']
            )
            db.session.add(feature_dataset)

        db.session.commit()
        return jsonify({
            'id': dataset.id,
            'status': 'success'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/analysis/<int:feature_id>/<int:dataset_id>', methods=['POST'])
def run_analysis(feature_id, dataset_id):
    try:
        # Update last_used timestamp for dataset
        dataset = Dataset.query.get(dataset_id)
        if dataset is None:
            return jsonify({'error': 'Dataset not found'}), 404
        dataset.last_used = datetime.utcnow()

        # Simulate analysis results
        import random
        result = {
            'accuracy': round(random.uniform(0.85, 0.99), 4),
            'processing_time': round(random.uniform(0.5, 2.0), 3),
            'results_data': {'processed_items': random.randint(100, 1000)}
        }

        analysis = AnalysisResult(
            dataset_id=dataset_id,
            feature_id=feature_id,
            results=result
        )
        db.session.add(analysis)
        db.session.commit()
        return jsonify(result)
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/analysis/save', methods=['POST'])
@jwt_required()
def save_analysis():
    data = request.get_json()
    try:
        analysis = AnalysisResult(
            dataset_id=data['dataset_id'],
            feature_id=data['feature_id'],
            results=data['results']
        )
        db.session.add(analysis)
        db.session.commit()
        
        return jsonify({
            'id': analysis.id,
            'status': 'success'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
