# Quick Start Guide

## Option 1: Install packages and use the runner (Recommended)

```bash
# Install required packages
pip3 install flask flask-cors numpy pandas matplotlib seaborn scikit-learn anndata

# Run the application
python3 run_app.py
```

## Option 2: Run directly from backend directory

```bash
# Install required packages  
pip3 install flask flask-cors numpy pandas matplotlib seaborn scikit-learn anndata

# Navigate to backend directory
cd backend

# Run Flask app directly
python3 app.py
```

## Option 3: Test the processor first

```bash
# Install required packages
pip3 install flask flask-cors numpy pandas matplotlib seaborn scikit-learn anndata

# Test the analysis processor
python3 test_processor.py
```

## Opening the Web Interface

After starting the server, you have two options:

### Option A: Direct file access (Simple)
- Open your web browser
- Navigate to: `file:///path/to/your/project/frontend/index.html`
- Or simply double-click on `frontend/index.html`

### Option B: Local web server (Better CORS handling)
```bash
# In a new terminal, navigate to frontend directory
cd frontend

# Serve using Python's built-in server
python3 -m http.server 8000

# Open browser to: http://localhost:8000
```

## Test with Sample Data

1. Start the backend server (port 5001)
2. Open the web interface
3. Upload the file: `data/SPA101.h5ad`
4. Configure analysis (default 300 HVGs is fine)
5. Start analysis and wait for completion
6. Explore results and chat with the bot!

## Troubleshooting

- **Port 5000 in use**: The app uses port 5001 by default
- **CORS errors**: Use Option B above for serving frontend
- **Module not found**: Make sure all packages are installed
- **File not found**: Check you're in the right directory

Happy analyzing! 🧬