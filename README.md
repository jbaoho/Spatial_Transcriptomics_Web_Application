# Spatial Transcriptomics Web Application

A comprehensive web application for analyzing spatial transcriptomics data (.h5ad files) with an intelligent chatbot powered by Amplify API. This application provides quality control analysis, highly variable gene selection, PCA visualization, spatial expression mapping, and context-aware AI assistance.

## 🚀 Features

### 📊 **Data Analysis Pipeline**
- **File Upload**: Secure drag-and-drop interface for .h5ad files (up to 500MB)
- **Quality Control**: Library size and gene detection distributions with statistical summaries
- **HVG Analysis**: Highly variable gene selection with customizable thresholds (default: 300)
- **PCA Visualization**: Principal component analysis with variance explanation
- **Spatial Mapping**: Expression visualization across tissue coordinates (when available)
- **Gene Processing**: Automatic Ensembl ID cleanup and deduplication

### 🌐 **Interactive Web Interface**
- **Modern UI**: Responsive design with professional styling and animations
- **Real-time Processing**: Background analysis with live progress tracking
- **Results Dashboard**: Comprehensive visualization gallery with downloadable plots
- **Session Management**: Secure, isolated processing per upload session

### 🤖 **Intelligent AI Chatbot**
- **Context-Aware**: Understands your specific analysis results and dataset
- **Scientific Expertise**: Explains QC metrics, HVG significance, and PCA interpretation
- **Natural Language**: Ask questions like "What do my QC metrics mean?" or "Show me the top HVGs"
- **Analysis Insights**: Provides biological context and methodology guidance

---

## 📋 System Requirements

- **Python**: 3.8 or higher
- **Memory**: 4GB RAM minimum (8GB recommended for large datasets)
- **Storage**: 2GB free disk space
- **Browser**: Modern web browser (Chrome, Firefox, Safari, Edge)
- **Platform**: macOS, Linux, or Windows

---

## ⚙️ Installation & Setup

### 1. **Project Setup**
```bash
# Navigate to the project directory
cd /path/to/Assignment7

# Check that you have the required files
ls
# Should show: backend/ frontend/ data/ README.md etc.
```

### 2. **Create Virtual Environment (Recommended)**
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# OR
venv\Scripts\activate     # On Windows
```

### 3. **Install Dependencies**
```bash
# Install all required packages
pip install flask flask-cors numpy pandas anndata matplotlib seaborn scikit-learn

# Verify installation
pip list | grep -E "(flask|numpy|pandas|anndata|matplotlib|seaborn|scikit-learn)"
```

### 4. **Start the Backend Server**
```bash
# Method 1: Direct execution (recommended)
cd backend
python app.py

# Method 2: Using the runner script
python3 run_app.py
```

**Expected output:**
```
🧬 Spatial Transcriptomics API Server
Status: ✅ Running on port 5001
* Running on all addresses (0.0.0.0)
* Running on http://127.0.0.1:5001
```

### 5. **Open the Web Interface**

**Option A: Direct File Access**
1. Keep the backend server running
2. Open your file browser
3. Navigate to the project folder → `frontend/`
4. Double-click on `index.html`

**Option B: Local Web Server (Better CORS handling)**
```bash
# Open a NEW terminal (keep backend running)
cd frontend
python3 -m http.server 8000

# Then open browser to: http://localhost:8000
```

---

## 🎯 Usage Guide

### **Step 1: Upload Your Data**
1. Open the web interface (frontend/index.html)
2. Drag and drop your .h5ad file or click "Browse Files"
3. Wait for upload confirmation (shows file size and session ID)

### **Step 2: Configure Analysis**
1. Set the number of highly variable genes (default: 300, range: 50-1000)
2. Click "Start Analysis"
3. Monitor real-time progress (Loading → Processing → Complete)

### **Step 3: Explore Results**
The results dashboard displays:
- **Dataset Info**: File statistics, spots, genes
- **Quality Control**: Library size and detection metrics
- **HVG Analysis**: Top variable genes and variance distribution  
- **PCA Results**: Principal component analysis with variance explained
- **Visualizations**: Interactive plots (QC, HVG, PCA, spatial)

### **Step 4: Interactive AI Assistant**
Once analysis completes, the chatbot becomes active. Try asking:
- **QC Questions**: "What do my quality control metrics indicate?"
- **Gene Analysis**: "Which genes are the most highly variable?"
- **Statistical Insights**: "How much variance do PC1 and PC2 explain?"
- **Spatial Context**: "Does my data have spatial coordinates?"
- **Methodology**: "What does this PCA result mean biologically?"

---

## 🧪 Testing with Sample Data

Test the application with the included sample dataset:

1. **Start the backend server**
2. **Open the web interface**
3. **Upload**: `data/SPA101.h5ad` (example spatial transcriptomics file)
4. **Configure**: Use default settings (300 HVGs)
5. **Analyze**: Click "Start Analysis" and wait ~1-2 minutes
6. **Explore**: View generated plots and statistics
7. **Chat**: Ask the AI assistant about your results!

**Expected results for sample data:**
- 691 spots × 17,923 genes
- QC metrics showing library size and gene detection distributions
- Top HVGs with variance analysis
- 2D PCA visualization
- Spatial expression plot (if coordinates available)

---

## 📁 Project Structure

```
Assignment7/
├── README.md                 # This comprehensive guide
├── QUICK_START.md           # Quick setup instructions
├── README_WEBAPP.md         # Detailed technical documentation
├── run_app.py               # Easy startup script
├── test_processor.py        # Analysis processor test
│
├── data/                    # Sample datasets
│   └── SPA101.h5ad         # Example spatial transcriptomics file
│
├── analysis_output/         # Example analysis outputs
│   ├── *.png               # Sample visualization plots
│   └── gene_names.txt      # Sample gene list
│
├── backend/                 # Flask API server
│   ├── app.py              # Main Flask application
│   ├── requirements.txt    # Python dependencies
│   │
│   ├── api/                # REST API endpoints
│   │   ├── upload.py       # File upload handling
│   │   ├── analysis.py     # Analysis processing
│   │   └── chat.py         # AI chatbot integration
│   │
│   ├── processors/         # Analysis engine
│   │   └── h5ad_processor.py # Core analysis logic
│   │
│   ├── utils/              # Utility modules
│   │   ├── file_handler.py # File management
│   │   └── amplify_client.py # AI chatbot client
│   │
│   ├── uploads/            # Temporary file storage
│   └── outputs/            # Analysis results storage
│
├── frontend/               # Web interface
│   ├── index.html          # Main web application
│   ├── css/
│   │   └── styles.css      # Professional styling
│   └── js/
│       └── app.js          # Interactive functionality
│
└── venv/                   # Virtual environment (after setup)
```

---

## 🔧 API Endpoints

The backend provides a RESTful API:

### **File Operations**
- `POST /api/upload` - Upload .h5ad files
- `GET /api/upload/status/<session_id>` - Check upload status

### **Analysis**
- `POST /api/analyze/<session_id>` - Start analysis
- `GET /api/analyze/<session_id>/status` - Check progress
- `GET /api/analyze/<session_id>/results` - Get results
- `GET /api/analyze/<session_id>/files/<filename>` - Download plots
- `GET /api/analyze/<session_id>/gene/<gene_name>` - Gene expression data

### **AI Chatbot**
- `POST /api/chat/<session_id>` - Send message to AI
- `GET /api/chat/<session_id>/context` - Get analysis context
- `GET /api/chat/help` - Get help information

### **Utility**
- `GET /api/health` - Server health check
- `GET /api` - API documentation

---

## 🚨 Troubleshooting

### **Common Issues & Solutions**

**1. Port Already in Use**
```bash
# Check what's using port 5001
lsof -i :5001

# Change port in backend/app.py line 95:
app.run(debug=True, host='0.0.0.0', port=5002)  # Use different port
```

**2. Module Import Errors**
```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install --force-reinstall flask flask-cors numpy pandas anndata matplotlib seaborn scikit-learn
```

**3. CORS/Connection Issues**
- Use Option B (local web server) for serving frontend
- Check that backend is running on port 5001
- Verify no firewall blocking localhost connections

**4. File Upload Failures**
- Ensure file is .h5ad format and under 500MB
- Check available disk space
- Verify file is valid AnnData format

**5. Analysis Crashes**
- Check Python logs in terminal
- Ensure all dependencies are installed
- Verify input file integrity with: `python test_processor.py`

**6. Matplotlib Threading Errors** (Already Fixed)
- The app now uses 'Agg' backend to prevent GUI threading issues
- All plots are generated in headless mode

### **Performance Tips**
- **Large files**: Allow extra time for processing (>100MB files may take 5-10 minutes)
- **Memory**: Close browser tabs if experiencing slowdowns
- **Storage**: Clean up old analysis results from `backend/outputs/`

---

## 🔒 Security & Privacy

- **Local Processing**: All data stays on your machine
- **Session Isolation**: Each upload gets a unique session ID
- **Temporary Storage**: Files are automatically cleaned up
- **No Internet**: Analysis works completely offline (except Amplify API calls)

---

## 🎓 Educational Use

This application is designed for:
- **Research**: Spatial transcriptomics data exploration
- **Education**: Learning bioinformatics analysis workflows  
- **Development**: Template for similar scientific web applications
- **AI Integration**: Example of context-aware chatbot implementation

---

## 📖 Additional Documentation

- **QUICK_START.md** - Minimal setup instructions
- **README_WEBAPP.md** - Detailed technical documentation
- **Amplify API Docs** - `amplify_api_documentation.pdf`

---

## 🤝 Support & Development

**For Issues:**
1. Check troubleshooting section above
2. Review console logs for error messages
3. Test with sample data first
4. Ensure all dependencies are correctly installed

**System Requirements:**
- Python 3.8+ with pip
- Modern web browser
- 4GB+ RAM for large datasets
- Internet connection (only for AI chatbot features)

---

**🧬 Happy analyzing your spatial transcriptomics data! ✨**

For quick setup, see `QUICK_START.md`. For technical details, see `README_WEBAPP.md`.

