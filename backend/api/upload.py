from flask import Blueprint, request, jsonify
import logging
import traceback
from utils.file_handler import FileHandler

upload_bp = Blueprint('upload', __name__)
file_handler = FileHandler()

@upload_bp.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        # Validate file
        is_valid, message = file_handler.validate_h5ad_file(file)
        if not is_valid:
            return jsonify({'error': message}), 400
        
        # Save file and get session ID
        file_path, session_id = file_handler.save_uploaded_file(file)
        
        logging.info(f"File uploaded successfully: {file_path}, session: {session_id}")
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'filename': file.filename,
            'message': 'File uploaded successfully'
        })
        
    except Exception as e:
        logging.error(f"Upload error: {str(e)}\n{traceback.format_exc()}")
        return jsonify({'error': f'Upload failed: {str(e)}'}), 500

@upload_bp.route('/upload/status/<session_id>', methods=['GET'])
def upload_status(session_id):
    """Check upload status and file info"""
    try:
        # Check if session exists
        files = file_handler.get_output_files(session_id)
        
        return jsonify({
            'session_id': session_id,
            'files_available': len(files) > 0,
            'available_files': list(files.keys())
        })
        
    except Exception as e:
        logging.error(f"Status check error: {str(e)}")
        return jsonify({'error': f'Status check failed: {str(e)}'}), 500