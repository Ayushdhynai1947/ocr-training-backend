from app import create_app
import os
import sys


# Determine which config to use based on environment
env = os.getenv('FLASK_ENV', 'production').lower()


if env == 'development':
    from app.config import DevelopmentConfig as Config
else:
    from app.config import ProductionConfig as Config
app = create_app(Config)

if __name__ == '__main__':
    upload_folder = app.config['UPLOAD_FOLDER']
    
    print("=" * 60)
    print("OCR Training Data API Server")
    print("=" * 60)
    print(f"Environment: {os.getenv('FLASK_ENV', 'production')}")
    print(f"Debug Mode: {os.getenv('FLASK_DEBUG', 'False')}")
    print(f"Host: {os.getenv('HOST', '0.0.0.0')}")
    print(f"Port: {os.getenv('PORT', '5000')}")
    print(f"Upload Folder: {upload_folder}")
    print(f"Upload Folder Exists: {os.path.exists(upload_folder)}")
    print("=" * 60)
    
    app.run(
        host=os.getenv('HOST', '0.0.0.0'),
        port=int(os.getenv('PORT', 5000)),
        debug=app.config.get('DEBUG', False)
    )