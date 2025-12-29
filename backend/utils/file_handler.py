import os
import uuid
import tempfile
import shutil
from typing import Optional, Tuple
from werkzeug.utils import secure_filename

class FileHandler:
    def __init__(self, upload_dir: str = "uploads", output_dir: str = "outputs", max_file_size: int = 500 * 1024 * 1024):  # 500MB
        self.upload_dir = upload_dir
        self.output_dir = output_dir
        self.max_file_size = max_file_size
        
        # Create directories if they don't exist
        os.makedirs(upload_dir, exist_ok=True)
        os.makedirs(output_dir, exist_ok=True)
    
    def validate_h5ad_file(self, file) -> Tuple[bool, str]:
        """Validate uploaded file"""
        if not file:
            return False, "No file provided"
            
        if not file.filename:
            return False, "No filename provided"
            
        if not file.filename.lower().endswith('.h5ad'):
            return False, "File must be a .h5ad file"
            
        # Check file size (this is approximate since we're streaming)
        file.seek(0, 2)  # Seek to end
        size = file.tell()
        file.seek(0)  # Reset to beginning
        
        if size > self.max_file_size:
            return False, f"File size exceeds maximum allowed size of {self.max_file_size // (1024*1024)}MB"
            
        return True, "Valid file"
    
    def save_uploaded_file(self, file) -> Tuple[str, str]:
        """Save uploaded file and return file path and unique ID"""
        # Generate unique ID for this upload session
        session_id = str(uuid.uuid4())
        
        # Secure the filename
        filename = secure_filename(file.filename)
        
        # Create session directory
        session_upload_dir = os.path.join(self.upload_dir, session_id)
        os.makedirs(session_upload_dir, exist_ok=True)
        
        # Save file
        file_path = os.path.join(session_upload_dir, filename)
        file.save(file_path)
        
        return file_path, session_id
    
    def create_output_directory(self, session_id: str) -> str:
        """Create output directory for analysis results"""
        output_path = os.path.join(self.output_dir, session_id)
        os.makedirs(output_path, exist_ok=True)
        return output_path
    
    def cleanup_session(self, session_id: str, keep_outputs: bool = True):
        """Clean up uploaded files and optionally outputs"""
        # Clean up uploaded files
        upload_session_dir = os.path.join(self.upload_dir, session_id)
        if os.path.exists(upload_session_dir):
            shutil.rmtree(upload_session_dir)
        
        # Optionally clean up outputs
        if not keep_outputs:
            output_session_dir = os.path.join(self.output_dir, session_id)
            if os.path.exists(output_session_dir):
                shutil.rmtree(output_session_dir)
    
    def get_output_files(self, session_id: str) -> dict:
        """Get list of output files for a session"""
        output_path = os.path.join(self.output_dir, session_id)
        if not os.path.exists(output_path):
            return {}
        
        files = {}
        for filename in os.listdir(output_path):
            file_path = os.path.join(output_path, filename)
            if os.path.isfile(file_path):
                files[filename] = file_path
        
        return files
    
    def file_exists(self, session_id: str, filename: str) -> bool:
        """Check if a specific output file exists"""
        file_path = os.path.join(self.output_dir, session_id, filename)
        return os.path.exists(file_path)