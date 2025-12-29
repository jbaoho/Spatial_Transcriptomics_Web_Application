from flask import Flask, jsonify
from flask_cors import CORS
import logging
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

# Set matplotlib backend before any plotting occurs
import matplotlib
matplotlib.use('Agg')

# Import blueprints
from api.upload import upload_bp
from api.analysis import analysis_bp
from api.chat import chat_bp

def create_app():
    app = Flask(__name__)
    
    # Configure CORS
    CORS(app, origins=['*'])  # Allow all origins for development
    
    # Configure logging
    logging.basicConfig(level=logging.INFO)
    
    # Create necessary directories
    os.makedirs('uploads', exist_ok=True)
    os.makedirs('outputs', exist_ok=True)
    
    # Register blueprints
    app.register_blueprint(upload_bp, url_prefix='/api')
    app.register_blueprint(analysis_bp, url_prefix='/api')
    app.register_blueprint(chat_bp, url_prefix='/api')
    
    # Health check endpoint
    @app.route('/api/health')
    def health_check():
        return jsonify({
            'status': 'healthy',
            'service': 'spatial-transcriptomics-analyzer',
            'version': '1.0.0'
        })
    
    # Root endpoint  
    @app.route('/')
    def root():
        return '''
        <html>
        <head><title>Spatial Transcriptomics API</title></head>
        <body style="font-family: Arial; padding: 40px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white;">
            <h1>🧬 Spatial Transcriptomics API Server</h1>
            <p><strong>Status:</strong> ✅ Running on port 5001</p>
            
            <div style="background: rgba(255,255,255,0.1); padding: 20px; border-radius: 10px; margin: 20px 0;">
                <h2>📍 How to Access the Web Interface:</h2>
                <ol>
                    <li><strong>Keep this server running</strong></li>
                    <li><strong>Open your file browser</strong></li>
                    <li><strong>Navigate to the project folder → frontend/</strong></li>
                    <li><strong>Double-click on index.html</strong></li>
                </ol>
                
                <p><strong>Alternative:</strong> Serve frontend with Python:</p>
                <code style="background: rgba(0,0,0,0.3); padding: 10px; display: block; border-radius: 5px; margin: 10px 0;">
                # In new terminal:<br/>
                cd frontend<br/>
                python3 -m http.server 8000<br/>
                # Then open: http://localhost:8000
                </code>
            </div>
            
            <div style="background: rgba(255,255,255,0.1); padding: 20px; border-radius: 10px;">
                <h3>🔗 API Endpoints:</h3>
                <ul>
                    <li><a href="/api" style="color: #87CEEB;">/api</a> - API info</li>
                    <li><a href="/api/health" style="color: #87CEEB;">/api/health</a> - Health check</li>
                    <li>/api/upload - File upload</li>
                    <li>/api/analyze/&lt;session&gt; - Analysis</li>
                    <li>/api/chat/&lt;session&gt; - Chatbot</li>
                </ul>
            </div>
        </body>
        </html>
        '''
    
    # API Root endpoint
    @app.route('/api')
    def api_root():
        return jsonify({
            'message': 'Spatial Transcriptomics Analysis API',
            'endpoints': {
                'upload': '/api/upload',
                'analyze': '/api/analyze/<session_id>',
                'chat': '/api/chat/<session_id>',
                'health': '/api/health'
            }
        })
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5001)