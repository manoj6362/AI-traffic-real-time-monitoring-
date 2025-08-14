from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
import os
import json
from datetime import datetime
import kaggle
from kaggle.api.kaggle_api_extended import KaggleApi
import pandas as pd
import shutil
import stat

kaggle_bp = Blueprint('kaggle', __name__)

# Constants
DATASET_DIR = os.path.join(os.path.dirname(__file__), 'datasets')
os.makedirs(DATASET_DIR, exist_ok=True)

class KaggleManager:
    def __init__(self):
        self.api = None
        self.is_configured = False

    def configure(self, username, key):
        try:
            # Save credentials
            kaggle_dir = os.path.expanduser('~/.kaggle')
            os.makedirs(kaggle_dir, exist_ok=True)
            with open(os.path.join(kaggle_dir, 'kaggle.json'), 'w') as f:
                json.dump({
                    "username": username,
                    "key": key
                }, f)
            
            # Set permissions (Windows-safe): try chmod, ignore if unsupported
            kaggle_file = os.path.join(kaggle_dir, 'kaggle.json')
            try:
                os.chmod(kaggle_file, 0o600)
            except Exception:
                # On Windows, set read-only attribute for others (best-effort)
                try:
                    os.chmod(kaggle_file, stat.S_IREAD | stat.S_IWRITE)
                except Exception:
                    pass
            
            # Initialize API
            self.api = KaggleApi()
            self.api.authenticate()
            self.is_configured = True
            return True
        except Exception as e:
            print(f"Error configuring Kaggle: {str(e)}")
            return False

kaggle_manager = KaggleManager()

@kaggle_bp.route('/configure', methods=['POST'])
def configure_kaggle():
    data = request.get_json()
    username = data.get('username')
    key = data.get('key')
    
    if not username or not key:
        return jsonify({'error': 'Username and key are required'}), 400
    
    success = kaggle_manager.configure(username, key)
    if success:
        return jsonify({'status': 'success'})
    else:
        return jsonify({'error': 'Failed to configure Kaggle'}), 500

@kaggle_bp.route('/datasets/search', methods=['GET'])
def search_datasets():
    if not kaggle_manager.is_configured:
        # Try auto-configure from env if available
        env_user = os.environ.get('KAGGLE_USERNAME')
        env_key = os.environ.get('KAGGLE_KEY')
        if env_user and env_key:
            kaggle_manager.configure(env_user, env_key)
        if not kaggle_manager.is_configured:
            return jsonify({'error': 'Kaggle not configured'}), 400
        
    query = request.args.get('query', '')
    try:
        datasets = kaggle_manager.api.dataset_list(search=query)
        results = []
        for d in datasets:
            # Kaggle API returns model objects; access via attrs
            ref = getattr(d, 'ref', None) or getattr(d, 'dataset_ref', None)
            title = getattr(d, 'title', None)
            size = getattr(d, 'size', None)
            last_updated = getattr(d, 'lastUpdated', None) or getattr(d, 'last_updated', None)
            download_count = getattr(d, 'downloadCount', None) or getattr(d, 'downloadCount', None)
            if ref and title:
                results.append({
                    'id': ref,
                    'title': title,
                    'size': size,
                    'lastUpdated': str(last_updated) if last_updated is not None else None,
                    'downloadCount': download_count
                })
        return jsonify(results)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@kaggle_bp.route('/datasets/download/<path:dataset_id>', methods=['POST'])
def download_dataset(dataset_id):
    if not kaggle_manager.is_configured:
        # Try auto-configure from env if available
        env_user = os.environ.get('KAGGLE_USERNAME')
        env_key = os.environ.get('KAGGLE_KEY')
        if env_user and env_key:
            kaggle_manager.configure(env_user, env_key)
        if not kaggle_manager.is_configured:
            return jsonify({'error': 'Kaggle not configured'}), 400
        
    try:
        local_path = os.path.join(DATASET_DIR, dataset_id.split('/')[-1])
        if not os.path.exists(local_path):
            kaggle_manager.api.dataset_download_files(dataset_id, path=local_path, unzip=True)
        
        from models import db, Dataset  # Defer import to avoid circular dependency

        # Get dataset details
        # Kaggle API does not provide a stable dataset_metadata method returning dict; create minimal metadata
        name = dataset_id.split('/')[-1].replace('-', ' ').title()

        # Avoid duplicate records for the same kaggle dataset
        existing = getattr(Dataset, 'query').filter_by(kaggle_id=dataset_id).first()
        if existing:
            dataset = existing
            dataset.local_path = local_path
        else:
            dataset = Dataset(
                name=name,
                kaggle_id=dataset_id,
                local_path=local_path,
                description=f'Imported from Kaggle: {dataset_id}',
                type='image' if any(str(f).lower().endswith(('.jpg', '.jpeg', '.png')) for f in os.listdir(local_path)) else 'tabular',
                source='kaggle'
            )
            db.session.add(dataset)
        db.session.commit()
        
        return jsonify({
            'status': 'success',
            'dataset': {
                'id': dataset.id,
                'name': dataset.name,
                'type': dataset.type
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
