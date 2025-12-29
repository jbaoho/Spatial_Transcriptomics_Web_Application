// Global variables
let currentSessionId = null;
let analysisResults = null;

// API configuration
const API_BASE_URL = 'http://localhost:5001/api';

// DOM elements
const uploadArea = document.getElementById('upload-area');
const fileInput = document.getElementById('file-input');
const browseBtn = document.getElementById('browse-btn');
const uploadProgress = document.getElementById('upload-progress');
const uploadProgressFill = document.getElementById('upload-progress-fill');
const uploadStatus = document.getElementById('upload-status');

const configSection = document.getElementById('config-section');
const hvgCountInput = document.getElementById('hvg-count');
const startAnalysisBtn = document.getElementById('start-analysis-btn');

const analysisSection = document.getElementById('analysis-section');
const analysisProgressFill = document.getElementById('analysis-progress-fill');
const analysisStatusText = document.getElementById('analysis-status');

const resultsSection = document.getElementById('results-section');
const fileInfoDiv = document.getElementById('file-info');
const qcStatsDiv = document.getElementById('qc-stats');
const hvgStatsDiv = document.getElementById('hvg-stats');
const pcaStatsDiv = document.getElementById('pca-stats');
const vizGrid = document.getElementById('viz-grid');

const chatMessages = document.getElementById('chat-messages');
const chatInput = document.getElementById('chat-input');
const sendChatBtn = document.getElementById('send-chat-btn');

const loadingOverlay = document.getElementById('loading-overlay');

// Initialize application
document.addEventListener('DOMContentLoaded', function() {
    setupEventListeners();
    console.log('Spatial Transcriptomics Analyzer initialized');
});

// Event listeners
function setupEventListeners() {
    // Upload functionality
    browseBtn.addEventListener('click', () => fileInput.click());
    fileInput.addEventListener('change', handleFileSelect);
    
    // Drag and drop
    uploadArea.addEventListener('dragover', handleDragOver);
    uploadArea.addEventListener('dragleave', handleDragLeave);
    uploadArea.addEventListener('drop', handleFileDrop);
    uploadArea.addEventListener('click', () => fileInput.click());
    
    // Analysis
    startAnalysisBtn.addEventListener('click', startAnalysis);
    
    // Chat
    sendChatBtn.addEventListener('click', sendChatMessage);
    chatInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendChatMessage();
        }
    });
}

// File handling
function handleFileSelect(event) {
    const file = event.target.files[0];
    if (file) {
        uploadFile(file);
    }
}

function handleDragOver(event) {
    event.preventDefault();
    uploadArea.classList.add('dragover');
}

function handleDragLeave(event) {
    event.preventDefault();
    uploadArea.classList.remove('dragover');
}

function handleFileDrop(event) {
    event.preventDefault();
    uploadArea.classList.remove('dragover');
    
    const files = event.dataTransfer.files;
    if (files.length > 0) {
        uploadFile(files[0]);
    }
}

// File upload
async function uploadFile(file) {
    // Validate file
    if (!file.name.toLowerCase().endsWith('.h5ad')) {
        showError('Please select a .h5ad file');
        return;
    }
    
    // Show progress
    document.getElementById('upload-section').style.display = 'block';
    uploadProgress.style.display = 'block';
    uploadProgressFill.style.width = '0%';
    uploadStatus.textContent = 'Uploading...';
    
    // Create form data
    const formData = new FormData();
    formData.append('file', file);
    
    try {
        // Simulate progress
        let progress = 0;
        const progressInterval = setInterval(() => {
            progress += 10;
            uploadProgressFill.style.width = `${Math.min(progress, 90)}%`;
        }, 100);
        
        const response = await fetch(`${API_BASE_URL}/upload`, {
            method: 'POST',
            body: formData
        });
        
        clearInterval(progressInterval);
        
        if (!response.ok) {
            throw new Error(`Upload failed: ${response.statusText}`);
        }
        
        const result = await response.json();
        
        if (result.success) {
            currentSessionId = result.session_id;
            uploadProgressFill.style.width = '100%';
            uploadStatus.textContent = `File uploaded successfully: ${result.filename}`;
            
            // Show configuration section
            setTimeout(() => {
                configSection.style.display = 'block';
                configSection.scrollIntoView({ behavior: 'smooth' });
            }, 1000);
            
        } else {
            throw new Error(result.error || 'Upload failed');
        }
        
    } catch (error) {
        console.error('Upload error:', error);
        showError(`Upload failed: ${error.message}`);
        uploadProgress.style.display = 'none';
    }
}

// Start analysis
async function startAnalysis() {
    if (!currentSessionId) {
        showError('Please upload a file first');
        return;
    }
    
    const hvgK = parseInt(hvgCountInput.value);
    
    // Show analysis section
    analysisSection.style.display = 'block';
    analysisSection.scrollIntoView({ behavior: 'smooth' });
    
    try {
        // Start analysis
        const response = await fetch(`${API_BASE_URL}/analyze/${currentSessionId}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ hvg_k: hvgK })
        });
        
        if (!response.ok) {
            throw new Error(`Analysis start failed: ${response.statusText}`);
        }
        
        const result = await response.json();
        
        if (result.success) {
            // Poll for progress
            pollAnalysisProgress();
        } else {
            throw new Error(result.error || 'Failed to start analysis');
        }
        
    } catch (error) {
        console.error('Analysis start error:', error);
        showError(`Failed to start analysis: ${error.message}`);
    }
}

// Poll analysis progress
async function pollAnalysisProgress() {
    try {
        const response = await fetch(`${API_BASE_URL}/analyze/${currentSessionId}/status`);
        const status = await response.json();
        
        // Update progress
        analysisProgressFill.style.width = `${status.progress}%`;
        analysisStatusText.textContent = status.message;
        
        if (status.status === 'completed') {
            // Analysis complete
            setTimeout(() => {
                loadAnalysisResults();
            }, 1000);
            
        } else if (status.status === 'error') {
            showError(`Analysis failed: ${status.message}`);
            
        } else if (status.status === 'processing') {
            // Continue polling
            setTimeout(pollAnalysisProgress, 2000);
        }
        
    } catch (error) {
        console.error('Progress polling error:', error);
        setTimeout(pollAnalysisProgress, 3000); // Retry
    }
}

// Load and display analysis results
async function loadAnalysisResults() {
    try {
        const response = await fetch(`${API_BASE_URL}/analyze/${currentSessionId}/results`);
        
        if (!response.ok) {
            throw new Error(`Failed to load results: ${response.statusText}`);
        }
        
        analysisResults = await response.json();
        
        // Display results
        displayFileInfo(analysisResults.file_info);
        displayQCStats(analysisResults.stats.qc);
        displayHVGStats(analysisResults.stats.hvg);
        displayPCAStats(analysisResults.stats.pca);
        displayVisualizations(analysisResults.files);
        
        // Show results section
        resultsSection.style.display = 'block';
        resultsSection.scrollIntoView({ behavior: 'smooth' });
        
        // Enable chat
        enableChat();
        
    } catch (error) {
        console.error('Results loading error:', error);
        showError(`Failed to load results: ${error.message}`);
    }
}

// Display functions
function displayFileInfo(fileInfo) {
    fileInfoDiv.innerHTML = `
        <div class="stat-item">
            <span class="stat-label">Filename:</span>
            <span class="stat-value">${fileInfo.filename}</span>
        </div>
        <div class="stat-item">
            <span class="stat-label">Number of Spots:</span>
            <span class="stat-value">${fileInfo.n_spots?.toLocaleString()}</span>
        </div>
        <div class="stat-item">
            <span class="stat-label">Number of Genes:</span>
            <span class="stat-value">${fileInfo.n_genes?.toLocaleString()}</span>
        </div>
        <div class="stat-item">
            <span class="stat-label">HVGs Selected:</span>
            <span class="stat-value">${fileInfo.hvg_k}</span>
        </div>
    `;
}

function displayQCStats(qcStats) {
    qcStatsDiv.innerHTML = `
        <div class="stat-item">
            <span class="stat-label">Library Size (Mean):</span>
            <span class="stat-value">${qcStats.lib_size_mean?.toFixed(0)}</span>
        </div>
        <div class="stat-item">
            <span class="stat-label">Library Size (Median):</span>
            <span class="stat-value">${qcStats.lib_size_median?.toFixed(0)}</span>
        </div>
        <div class="stat-item">
            <span class="stat-label">Detected Genes (Mean):</span>
            <span class="stat-value">${qcStats.detected_genes_mean?.toFixed(0)}</span>
        </div>
        <div class="stat-item">
            <span class="stat-label">Detected Genes (Median):</span>
            <span class="stat-value">${qcStats.detected_genes_median?.toFixed(0)}</span>
        </div>
    `;
}

function displayHVGStats(hvgStats) {
    const topGenes = hvgStats.hvg_list?.slice(0, 5).join(', ') || 'N/A';
    
    hvgStatsDiv.innerHTML = `
        <div class="stat-item">
            <span class="stat-label">Top HVG:</span>
            <span class="stat-value">${hvgStats.top_hvg_gene}</span>
        </div>
        <div class="stat-item">
            <span class="stat-label">Variance Threshold:</span>
            <span class="stat-value">${hvgStats.variance_threshold?.toFixed(4)}</span>
        </div>
        <div class="stat-item">
            <span class="stat-label">Max Variance:</span>
            <span class="stat-value">${hvgStats.max_variance?.toFixed(4)}</span>
        </div>
        <div class="stat-item" style="border-bottom: none;">
            <span class="stat-label">Top 5 HVGs:</span>
            <span class="stat-value" style="font-size: 0.9rem;">${topGenes}</span>
        </div>
    `;
}

function displayPCAStats(pcaStats) {
    const varianceExplained = pcaStats.explained_variance_ratio || [];
    
    pcaStatsDiv.innerHTML = `
        <div class="stat-item">
            <span class="stat-label">PC1 Variance:</span>
            <span class="stat-value">${(varianceExplained[0] * 100)?.toFixed(1)}%</span>
        </div>
        <div class="stat-item">
            <span class="stat-label">PC2 Variance:</span>
            <span class="stat-value">${(varianceExplained[1] * 100)?.toFixed(1)}%</span>
        </div>
        <div class="stat-item">
            <span class="stat-label">Total Explained:</span>
            <span class="stat-value">${(pcaStats.total_variance_explained * 100)?.toFixed(1)}%</span>
        </div>
    `;
}

function displayVisualizations(files) {
    const visualizations = [
        { key: 'qc_plot', title: 'Quality Control Distribution', filename: 'qc_distribution.png' },
        { key: 'hvg_variance_plot', title: 'HVG Variance Distribution', filename: 'hvg_variance.png' },
        { key: 'pca_plot', title: 'PCA Analysis', filename: 'pca_hvg.png' },
        { key: 'spatial_plot', title: 'Spatial Expression', filename: 'spatial_expression.png' }
    ];
    
    vizGrid.innerHTML = '';
    
    visualizations.forEach(viz => {
        if (files[viz.key] || files[viz.filename]) {
            const vizItem = document.createElement('div');
            vizItem.className = 'viz-item';
            
            vizItem.innerHTML = `
                <img src="${API_BASE_URL}/analyze/${currentSessionId}/files/${viz.filename}" 
                     alt="${viz.title}" 
                     onerror="this.style.display='none'">
                <div class="viz-item-title">${viz.title}</div>
            `;
            
            vizGrid.appendChild(vizItem);
        }
    });
}

// Chat functionality
function enableChat() {
    chatInput.disabled = false;
    sendChatBtn.disabled = false;
    chatInput.placeholder = "Ask about your analysis results...";
    
    // Add welcome message with context
    addChatMessage(
        "Great! Your analysis is complete. I now have access to your results and can answer questions about quality control, highly variable genes, PCA analysis, and spatial patterns. What would you like to know?",
        'bot'
    );
}

async function sendChatMessage() {
    const message = chatInput.value.trim();
    if (!message) return;
    
    // Add user message
    addChatMessage(message, 'user');
    chatInput.value = '';
    
    // Show loading
    const loadingMessage = addChatMessage('Thinking...', 'bot', true);
    
    try {
        const response = await fetch(`${API_BASE_URL}/chat/${currentSessionId}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ message: message })
        });
        
        if (!response.ok) {
            throw new Error(`Chat request failed: ${response.statusText}`);
        }
        
        const result = await response.json();
        
        // Remove loading message
        loadingMessage.remove();
        
        // Add bot response
        addChatMessage(result.response, 'bot');
        
    } catch (error) {
        console.error('Chat error:', error);
        loadingMessage.remove();
        addChatMessage('Sorry, I encountered an error while processing your request.', 'bot');
    }
}

function addChatMessage(message, sender, isLoading = false) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}-message`;
    
    const icon = sender === 'bot' ? '<i class="fas fa-robot"></i>' : '<i class="fas fa-user"></i>';
    
    messageDiv.innerHTML = `
        <div class="message-content">
            ${icon}
            <span>${message}</span>
        </div>
    `;
    
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    return messageDiv;
}

// Utility functions
function showError(message) {
    const errorDiv = document.createElement('div');
    errorDiv.className = 'error-message';
    errorDiv.textContent = message;
    
    // Insert at the top of the container
    const container = document.querySelector('.container');
    container.insertBefore(errorDiv, container.firstChild);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        if (errorDiv.parentNode) {
            errorDiv.parentNode.removeChild(errorDiv);
        }
    }, 5000);
}

function showLoading(show = true) {
    loadingOverlay.style.display = show ? 'flex' : 'none';
}