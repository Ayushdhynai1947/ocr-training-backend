import os
from pathlib import Path

basedir = Path(__file__).parent.parent


class Config:
    """Base configuration"""
    
    # Flask settings
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # Upload settings
    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', 
                              str(basedir / 'data' / 'ocr-dataset' / 'ground-truth'))
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    
    # Allowed file extensions
    ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'tif', 'tiff', 'bmp'}
    ALLOWED_TEXT_EXTENSIONS = {'txt'}
    
    # Image processing settings
    MAX_IMAGE_DIMENSION = 3000
    PNG_COMPRESSION = 9
    
    # Logging
    LOG_FOLDER = str(basedir / 'logs')
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    # Application info
    APP_NAME = 'OCR Training Data API'
    APP_VERSION = '1.0.0'


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    FLASK_ENV = 'development'
    UPLOAD_FOLDER = str(Path(__file__).parent.parent / 'data' / 'ocr-dataset' / 'ground-truth')


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    FLASK_ENV = 'production'


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    UPLOAD_FOLDER = str(Path(__file__).parent.parent / 'tests' / 'test_data')