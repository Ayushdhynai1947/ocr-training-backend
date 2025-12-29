from flask import Flask
from app.config import Config
from app.utils.logger import setup_logger
import os
from flask_cors import CORS


def create_app(config_class=Config):
    """
    Application factory pattern
    Creates and configures the Flask application
    """
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    
    # Enable CORS for frontend integration
    
    CORS(app, resources={
        r"/api/*": {
            "origins": ["http://localhost:5173", "http://localhost:3000", "*"],
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"],
            "expose_headers": ["Content-Type"],
            "supports_credentials": True
        },
        r"/health": {"origins": "*"},
        r"/status": {"origins": "*"}
    })
    
    # Setup logging
    setup_logger(app)
    
    # Ensure directories exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['LOG_FOLDER'], exist_ok=True)
    
    # Register blueprints
    from app.routes.training_routes import training_bp
    from app.routes.health_routes import health_bp
    
    app.register_blueprint(health_bp)
    app.register_blueprint(training_bp, url_prefix='/api')
    
    # Register error handlers
    register_error_handlers(app)
    
    return app


def register_error_handlers(app):
    """Register custom error handlers"""
    from flask import jsonify
    
    @app.errorhandler(404)
    def not_found(e):
        return jsonify({
            'success': False,
            'error': 'Resource not found'
        }), 404
    
    @app.errorhandler(413)
    def too_large(e):
        return jsonify({
            'success': False,
            'error': 'File too large. Maximum size is 16MB'
        }), 413
    
    @app.errorhandler(500)
    def internal_error(e):
        app.logger.error(f'Internal error: {str(e)}')
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500