#!/usr/bin/env python3

import sys
import os

# Store original directory
original_dir = os.getcwd()

# Add backend directory to Python path
backend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend')
sys.path.insert(0, backend_dir)

# Import and run the Flask app
try:
    # Change to backend directory
    os.chdir(backend_dir)
    
    from app import create_app
    app = create_app()
    
    print("Starting Spatial Transcriptomics Analyzer on http://localhost:5001")
    print("Open frontend/index.html in your browser to use the application")
    print("Press CTRL+C to stop the server")
    
    # Run with reloader disabled to avoid path issues
    app.run(debug=False, host='0.0.0.0', port=5001)
    
except ImportError as e:
    print(f"Import error: {e}")
    print("Please install required packages:")
    print("pip3 install flask flask-cors numpy pandas matplotlib seaborn scikit-learn anndata")
    sys.exit(1)
except KeyboardInterrupt:
    print("\nServer stopped by user")
    os.chdir(original_dir)
except Exception as e:
    print(f"Server error: {e}")
    os.chdir(original_dir)
    sys.exit(1)