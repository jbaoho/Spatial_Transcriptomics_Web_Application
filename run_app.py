#!/usr/bin/env python3
"""
Simple Flask app runner - run this from the project root directory
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, '.')
sys.path.insert(0, './backend')

try:
    # Change to backend directory for proper file paths
    os.chdir('backend')
    
    # Import and create Flask app
    from app import create_app
    
    app = create_app()
    
    print("🚀 Starting Spatial Transcriptomics Analyzer")
    print("📍 Server: http://localhost:5001")
    print("🌐 Frontend: Open frontend/index.html in your browser")
    print("⚠️  Note: Make sure to open frontend/index.html with a local server or file:// protocol")
    print("📖 For instructions, see README_WEBAPP.md")
    print("⏹️  Press CTRL+C to stop")
    print("-" * 60)
    
    # Run the app
    app.run(host='0.0.0.0', port=5001, debug=False)
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("\n📦 Please install required packages:")
    print("pip3 install flask flask-cors numpy pandas matplotlib seaborn scikit-learn anndata")
    print("\n📁 Make sure you're running this from the project root directory")
    
except FileNotFoundError:
    print("❌ Backend directory not found!")
    print("📁 Make sure you're running this from the project root directory")
    print("The directory structure should be:")
    print("  project-root/")
    print("  ├── run_app.py (this file)")
    print("  ├── backend/")
    print("  └── frontend/")
    
except Exception as e:
    print(f"❌ Error starting server: {e}")