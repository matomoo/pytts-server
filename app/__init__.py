from flask import Flask
import os

def create_app():
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')
    app.config['AUDIO_FOLDER'] = os.path.join(os.path.dirname(__file__), 'static/audio')
    app.config['MAX_TEXT_LENGTH'] = 2000
    
    # Ensure audio directory exists
    if not os.path.exists(app.config['AUDIO_FOLDER']):
        os.makedirs(app.config['AUDIO_FOLDER'])
    
    from .routes import main
    app.register_blueprint(main)
    
    return app