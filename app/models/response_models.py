"""
Response models for API endpoints
"""
from flask import jsonify


def success_response(message, data=None, status_code=200):
    """Create success response"""
    response = {
        'success': True,
        'message': message
    }
    
    if data is not None:
        response['data'] = data
    
    return jsonify(response), status_code


def error_response(error, status_code=400):
    """Create error response"""
    return jsonify({
        'success': False,
        'error': error
    }), status_code