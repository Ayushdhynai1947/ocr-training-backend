"""
Training data upload and management routes
"""
from flask import Blueprint, request, jsonify, current_app
from app.services.image_processing import ImageProcessingService
from app.services.file_service import FileService
from app.utils.validators import validate_upload_request
from app.models.response_models import success_response, error_response

training_bp = Blueprint('training', __name__)


@training_bp.route('/upload-training-data', methods=['POST'])
def upload_training_data():
    """
    Upload image and ground truth text for OCR training
    
    Expected form data:
    - image: image file (PNG, JPG, etc.)
    - ground_truth: text file containing correct text
    """
    try:
        # Validate request
        is_valid, error_message = validate_upload_request(request)
        if not is_valid:
            return error_response(error_message, 400)
        
        image_file = request.files['image']
        gt_file = request.files['ground_truth']
        
        # Process files
        file_service = FileService(current_app.config)
        image_service = ImageProcessingService(current_app.config)
        
        # Generate unique filename
        base_filename = file_service.generate_unique_filename()
        
        # Save and process image
        temp_path = file_service.save_temp_file(image_file, base_filename)
        processed_path = file_service.get_processed_image_path(base_filename)
        
        success, message = image_service.preprocess_image(temp_path, processed_path)
        
        # Clean up temp file
        file_service.remove_file(temp_path)
        
        if not success:
            return error_response(f'Image preprocessing failed: {message}', 500)
        
        # Save ground truth
        gt_content = file_service.save_ground_truth(gt_file, base_filename)
        
        if not gt_content:
            file_service.remove_file(processed_path)
            return error_response('Ground truth text cannot be empty', 400)
        
        current_app.logger.info(f'Successfully saved training pair: {base_filename}')
        
        return success_response(
            message='Training data uploaded and processed successfully',
            data={
                'base_filename': base_filename,
                'image_file': f'{base_filename}.png',
                'ground_truth_file': f'{base_filename}.gt.txt',
                'ground_truth_text': gt_content,
                'text_length': len(gt_content)
            },
            status_code=201
        )
        
    except Exception as e:
        current_app.logger.error(f'Error processing upload: {str(e)}')
        return error_response(f'Internal server error: {str(e)}', 500)


@training_bp.route('/training-data/count', methods=['GET'])
def get_training_data_count():
    """Get count of training samples"""
    try:
        file_service = FileService(current_app.config)
        counts = file_service.get_file_counts()
        
        return success_response(
            message='Training data count retrieved successfully',
            data=counts
        )
        
    except Exception as e:
        current_app.logger.error(f'Error getting count: {str(e)}')
        return error_response(str(e), 500)


@training_bp.route('/training-data/list', methods=['GET'])
def list_training_data():
    """List all training data pairs"""
    try:
        file_service = FileService(current_app.config)
        pairs = file_service.list_training_pairs()
        
        return success_response(
            message='Training data list retrieved successfully',
            data={
                'total_pairs': len(pairs),
                'training_pairs': pairs
            }
        )
        
    except Exception as e:
        current_app.logger.error(f'Error listing training data: {str(e)}')
        return error_response(str(e), 500)