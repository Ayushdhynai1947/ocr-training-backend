"""
Request validation utilities
"""


def allowed_file(filename, allowed_extensions):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in allowed_extensions


def validate_upload_request(request):
    """
    Validate upload request
    
    Returns:
        tuple: (is_valid, error_message)
    """
    from flask import current_app
    
    # Check files exist
    if 'image' not in request.files or 'ground_truth' not in request.files:
        return False, 'Both image and ground_truth files are required'
    
    image_file = request.files['image']
    gt_file = request.files['ground_truth']
    
    # Check filenames
    if image_file.filename == '' or gt_file.filename == '':
        return False, 'Both files must have valid filenames'
    
    # Check image extension
    if not allowed_file(image_file.filename, 
                       current_app.config['ALLOWED_IMAGE_EXTENSIONS']):
        allowed = ', '.join(current_app.config['ALLOWED_IMAGE_EXTENSIONS'])
        return False, f'Image file must be one of: {allowed}'
    
    # Check ground truth extension
    if not allowed_file(gt_file.filename,
                       current_app.config['ALLOWED_TEXT_EXTENSIONS']):
        return False, 'Ground truth file must be a .txt file'
    
    return True, None