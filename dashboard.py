from flask import Blueprint, jsonify
import pandas as pd
import os
from models import db, Dataset

dashboard_bp = Blueprint('dashboard', __name__)

def find_csv_file(directory):
    for root, _, files in os.walk(directory):
        for file in files:
            if file.endswith('.csv'):
                return os.path.join(root, file)
    return None

@dashboard_bp.route('/analyze/<int:dataset_id>', methods=['GET'])
def analyze_dataset(dataset_id):
    dataset = Dataset.query.get(dataset_id)
    if not dataset or not dataset.local_path:
        return jsonify({'error': 'Dataset not found or path not set'}), 404

    csv_file = find_csv_file(dataset.local_path)
    if not csv_file:
        return jsonify({'error': 'No CSV file found in the dataset directory'}), 404

    try:
        df = pd.read_csv(csv_file)

        # Basic info
        num_rows, num_cols = df.shape
        columns = df.columns.tolist()

        # Column analysis
        analysis = []
        for col in columns:
            col_data = df[col]
            col_info = {
                'name': col,
                'dtype': str(col_data.dtype)
            }

            if pd.api.types.is_numeric_dtype(col_data.dtype):
                col_info['type'] = 'numerical'
                col_info['stats'] = col_data.describe().to_dict()
            else:
                col_info['type'] = 'categorical'
                # Get top 10 value counts for brevity in dashboard
                value_counts = col_data.value_counts().nlargest(10).to_dict()
                col_info['value_counts'] = {str(k): v for k, v in value_counts.items()}

            analysis.append(col_info)

        return jsonify({
            'dataset_name': dataset.name,
            'num_rows': num_rows,
            'num_cols': num_cols,
            'analysis': analysis
        })

    except Exception as e:
        return jsonify({'error': f'Error analyzing dataset: {str(e)}'}), 500
