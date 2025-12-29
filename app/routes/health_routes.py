from flask import Blueprint, jsonify, current_app
import os

health_bp = Blueprint('health', __name__)


@health_bp.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint
    Returns application status and version
    """
    return jsonify({
        'status': 'healthy',
        'service': current_app.config['APP_NAME'],
        'version': current_app.config['APP_VERSION'],
        'environment': current_app.config.get('FLASK_ENV', 'production')
    }), 200


@health_bp.route('/status', methods=['GET'])
def system_status():
    """
    System status endpoint
    Returns detailed system information
    """
    upload_folder = current_app.config['UPLOAD_FOLDER']
    
    try:
        files = os.listdir(upload_folder) if os.path.exists(upload_folder) else []
        png_files = [f for f in files if f.endswith('.png')]
        gt_files = [f for f in files if f.endswith('.gt.txt')]
        
        return jsonify({
            'status': 'operational',
            'storage': {
                'upload_folder': upload_folder,
                'folder_exists': os.path.exists(upload_folder),
                'total_files': len(files),
                'image_files': len(png_files),
                'ground_truth_files': len(gt_files)
            },
            'config': {
                'max_file_size_mb': current_app.config['MAX_CONTENT_LENGTH'] / (1024 * 1024),
                'allowed_image_formats': list(current_app.config['ALLOWED_IMAGE_EXTENSIONS'])
            }
        }), 200
        
    except Exception as e:
        current_app.logger.error(f'Error getting system status: {str(e)}')
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500