# Spatial Transcriptomics Web Application

A comprehensive web application for analyzing .h5ad spatial transcriptomics files with quality control, highly variable gene analysis, PCA visualization, and an intelligent chatbot powered by Amplify API.

## 🚀 Features

### Data Analysis Pipeline
- **File Upload**: Secure drag-and-drop upload for .h5ad files
- **Quality Control**: Library size and gene detection analysis
- **HVG Analysis**: Highly variable gene selection and visualization
- **PCA Visualization**: Principal component analysis with variance explanation
- **Spatial Mapping**: Expression patterns across tissue coordinates (when available)

### Interactive Interface
- **Real-time Processing**: Background analysis with progress tracking
- **Results Dashboard**: Comprehensive visualization gallery
- **Download Results**: Export plots and gene lists
- **Responsive Design**: Works on desktop and mobile devices

### Intelligent Chatbot
- **Context-Aware**: Understands your specific analysis results
- **Analysis Insights**: Explains QC metrics, HVG significance, PCA interpretation
- **Query Capabilities**: Ask about specific genes, patterns, and methodologies
- **Amplify API Integration**: Powered by enterprise-grade AI

## 📋 Requirements

### System Requirements
- Python 3.8 or higher
- Modern web browser (Chrome, Firefox, Safari, Edge)
- 4GB RAM minimum (8GB recommended for large datasets)
- 2GB free disk space

### Python Dependencies
```bash
flask==3.1.2
flask-cors==6.0.1
numpy>=2.3.3
pandas>=2.3.3
anndata>=0.12.2
matplotlib>=3.10.6
seaborn>=0.13.2
scikit-learn>=1.7.2
```

## 🛠 Installation & Setup

### 1. Clone or Extract Project
```bash
# If from git
git clone <repository-url>
cd spatial-transcriptomics-analyzer

# Or extract ZIP file
unzip spatial-transcriptomics-analyzer.zip
cd spatial-transcriptomics-analyzer
```

### 2. Create Virtual Environment (Recommended)
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\\Scripts\\activate
```

### 3. Install Dependencies
```bash
# Install all required packages
pip install flask flask-cors numpy pandas anndata matplotlib seaborn scikit-learn

# Or install from requirements file
cd backend
pip install -r requirements.txt
```

### 4. Start the Application
```bash
# Method 1: Use the startup script (recommended)
python3 start_server.py

# Method 2: Direct Flask execution
cd backend
python app.py
```

The server will start on `http://localhost:5001`

### 5. Open the Web Interface
- Open your web browser
- Navigate to the `frontend/index.html` file
- Or serve it through a local web server:
```bash
# Option 1: Python built-in server
cd frontend
python3 -m http.server 8000
# Then open http://localhost:8000

# Option 2: Node.js serve (if available)
npx serve frontend
```

## 📁 Project Structure

```
spatial-transcriptomics-analyzer/
├── README_WEBAPP.md          # This file
├── start_server.py           # Easy startup script
├── data/                     # Sample data
│   └── SPA101.h5ad          # Example spatial transcriptomics file
├── analysis_output/          # Example analysis outputs
│   ├── *.png                # Example visualization plots
│   └── gene_names.txt       # Example gene list
├── backend/                  # Flask API server
│   ├── app.py               # Main Flask application
│   ├── requirements.txt     # Python dependencies
│   ├── api/                 # API endpoints
│   │   ├── upload.py        # File upload handling
│   │   ├── analysis.py      # Analysis processing
│   │   └── chat.py          # Chatbot integration
│   ├── processors/          # Analysis engine
│   │   └── h5ad_processor.py # Core analysis logic
│   ├── utils/               # Utility modules
│   │   ├── file_handler.py  # File management
│   │   └── amplify_client.py # Chatbot API client
│   ├── uploads/             # Temporary file storage
│   └── outputs/             # Analysis results storage
└── frontend/                # Web interface
    ├── index.html           # Main web page
    ├── css/                 # Stylesheets
    │   └── styles.css       # Application styling
    └── js/                  # JavaScript
        └── app.js           # Frontend logic
```

## 🎯 Usage Guide

### Step 1: Upload Your Data
1. Open the web interface
2. Drag and drop your .h5ad file or click "Browse Files"
3. Wait for upload confirmation

### Step 2: Configure Analysis
1. Set the number of highly variable genes (default: 300)
2. Click "Start Analysis"
3. Monitor progress in real-time

### Step 3: Explore Results
- **Dataset Info**: File statistics and metadata
- **Quality Control**: Library size and gene detection metrics
- **HVG Analysis**: Top variable genes and variance distribution
- **PCA Results**: Principal component analysis visualization
- **Spatial Plots**: Expression patterns across tissue (if available)

### Step 4: Interactive Analysis
- Use the chatbot to ask questions about your results
- Example queries:
  - "What do my QC metrics mean?"
  - "Show me the top 10 highly variable genes"
  - "How much variance do PC1 and PC2 explain?"
  - "Does my data have spatial coordinates?"

## 🔧 API Endpoints

### File Upload
- `POST /api/upload` - Upload .h5ad file
- `GET /api/upload/status/<session_id>` - Check upload status

### Analysis
- `POST /api/analyze/<session_id>` - Start analysis
- `GET /api/analyze/<session_id>/status` - Check analysis progress
- `GET /api/analyze/<session_id>/results` - Get analysis results
- `GET /api/analyze/<session_id>/files/<filename>` - Download result files
- `GET /api/analyze/<session_id>/gene/<gene_name>` - Get gene expression data

### Chat
- `POST /api/chat/<session_id>` - Send chat message
- `GET /api/chat/<session_id>/context` - Get available analysis context
- `GET /api/chat/help` - Get chat help information

### Utility
- `GET /api/health` - Health check
- `GET /api` - API information

## 🎨 Customization

### Amplify API Integration
To use the real Amplify API instead of the mock implementation:

1. Update `backend/utils/amplify_client.py`:
```python
def __init__(self, api_url: str = None, api_key: str = None):
    self.api_url = api_url or "YOUR_AMPLIFY_API_URL"
    self.api_key = api_key or "YOUR_AMPLIFY_API_KEY"
```

2. Uncomment the real API call in `chat_with_context` method

### Styling
- Modify `frontend/css/styles.css` to customize appearance
- Colors, fonts, layout can be adjusted
- Responsive breakpoints are included

### Analysis Parameters
- Adjust default HVG count in `frontend/js/app.js`
- Modify analysis parameters in `backend/processors/h5ad_processor.py`

## 🚨 Troubleshooting

### Common Issues

**1. Port Already in Use**
```bash
# Change port in backend/app.py
app.run(debug=True, host='0.0.0.0', port=5002)  # Use different port
```

**2. CORS Issues**
- Ensure frontend is served from the same domain or allowed origin
- Check CORS configuration in `backend/app.py`

**3. Module Import Errors**
```bash
# Reinstall dependencies
pip install --force-reinstall -r backend/requirements.txt
```

**4. File Upload Failures**
- Check file size limits (default: 500MB)
- Ensure .h5ad file format
- Verify disk space availability

**5. Analysis Errors**
- Check Python logs in terminal
- Ensure all dependencies are installed
- Verify input file is valid AnnData format

### Performance Optimization
- For large files (>100MB), increase timeout values
- Consider using background task queues (Celery) for production
- Monitor memory usage during analysis

## 📊 Example Data

The project includes sample data:
- `data/SPA101.h5ad` - Example spatial transcriptomics dataset
- `analysis_output/` - Example output files and visualizations

You can test the application with this sample data to understand the workflow.

## 🔒 Security Notes

- Files are stored temporarily and cleaned up after processing
- Session-based isolation prevents data mixing
- Input validation prevents malicious file uploads
- CORS configured for local development

## 📄 License

This project is for educational and research purposes. Please ensure compliance with your institution's data handling policies when processing sensitive genomics data.

## 🤝 Support

For issues or questions:
1. Check the troubleshooting section above
2. Review console logs for error messages
3. Verify all dependencies are properly installed
4. Ensure Python version compatibility (3.8+)

---

**Enjoy exploring your spatial transcriptomics data!** 🧬✨