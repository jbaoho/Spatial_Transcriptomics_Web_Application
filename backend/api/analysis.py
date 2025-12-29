from flask import Blueprint, request, jsonify, send_file
import logging
import traceback
import os
import threading
from processors.h5ad_processor import H5ADProcessor
from utils.file_handler import FileHandler

analysis_bp = Blueprint('analysis', __name__)
file_handler = FileHandler()

# Store analysis status and results
analysis_status = {}
analysis_results = {}

@analysis_bp.route('/analyze/<session_id>', methods=['POST'])
def start_analysis(session_id):
    """Start analysis of uploaded file"""
    try:
        # Get parameters
        hvg_k = request.json.get('hvg_k', 300) if request.is_json else 300
        
        # Find uploaded file
        upload_files = file_handler.get_output_files(session_id)
        upload_dir = os.path.join(file_handler.upload_dir, session_id)
        
        if not os.path.exists(upload_dir):
            return jsonify({'error': 'Session not found or no files uploaded'}), 404
        
        # Find the h5ad file
        h5ad_file = None
        for filename in os.listdir(upload_dir):
            if filename.lower().endswith('.h5ad'):
                h5ad_file = os.path.join(upload_dir, filename)
                break
        
        if not h5ad_file:
            return jsonify({'error': 'No .h5ad file found in session'}), 404
        
        # Set status to processing
        analysis_status[session_id] = {
            'status': 'processing',
            'progress': 0,
            'message': 'Starting analysis...'
        }
        
        # Start analysis in background thread
        def run_analysis():
            try:
                # Ensure matplotlib backend is set in this thread
                import matplotlib
                matplotlib.use('Agg')
                
                analysis_status[session_id]['message'] = 'Loading data...'
                analysis_status[session_id]['progress'] = 10
                
                processor = H5ADProcessor()
                output_dir = file_handler.create_output_directory(session_id)
                
                analysis_status[session_id]['message'] = 'Processing data...'
                analysis_status[session_id]['progress'] = 30
                
                results = processor.process_file(h5ad_file, output_dir, hvg_k)
                
                analysis_status[session_id]['message'] = 'Analysis complete'
                analysis_status[session_id]['progress'] = 100
                analysis_status[session_id]['status'] = 'completed'
                
                # Store results and processor for later queries
                analysis_results[session_id] = {
                    'results': results,
                    'processor': processor
                }
                
            except Exception as e:
                logging.error(f"Analysis error: {str(e)}\n{traceback.format_exc()}")
                analysis_status[session_id] = {
                    'status': 'error',
                    'progress': 0,
                    'message': f'Analysis failed: {str(e)}'
                }
        
        # Start analysis thread
        thread = threading.Thread(target=run_analysis)
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'message': 'Analysis started',
            'hvg_k': hvg_k
        })
        
    except Exception as e:
        logging.error(f"Analysis start error: {str(e)}\n{traceback.format_exc()}")
        return jsonify({'error': f'Failed to start analysis: {str(e)}'}), 500

@analysis_bp.route('/analyze/<session_id>/status', methods=['GET'])
def analysis_status_check(session_id):
    """Check analysis status"""
    try:
        status = analysis_status.get(session_id, {
            'status': 'not_found',
            'progress': 0,
            'message': 'No analysis found for this session'
        })
        
        return jsonify(status)
        
    except Exception as e:
        logging.error(f"Status check error: {str(e)}")
        return jsonify({'error': f'Status check failed: {str(e)}'}), 500

@analysis_bp.route('/analyze/<session_id>/results', methods=['GET'])
def get_analysis_results(session_id):
    """Get analysis results"""
    try:
        if session_id not in analysis_results:
            return jsonify({'error': 'No results found for this session'}), 404
        
        results = analysis_results[session_id]['results']
        
        # Return results without file paths (they'll be served separately)
        safe_results = {
            'file_info': results.get('file_info', {}),
            'stats': results.get('stats', {}),
            'files': {k: os.path.basename(v) for k, v in results.get('files', {}).items()}
        }
        
        return jsonify(safe_results)
        
    except Exception as e:
        logging.error(f"Results retrieval error: {str(e)}")
        return jsonify({'error': f'Failed to retrieve results: {str(e)}'}), 500

@analysis_bp.route('/analyze/<session_id>/files/<filename>', methods=['GET'])
def get_analysis_file(session_id, filename):
    """Serve analysis output files"""
    try:
        if session_id not in analysis_results:
            return jsonify({'error': 'No results found for this session'}), 404
        
        output_dir = file_handler.create_output_directory(session_id)
        file_path = os.path.join(output_dir, filename)
        
        if not os.path.exists(file_path):
            return jsonify({'error': 'File not found'}), 404
        
        return send_file(file_path)
        
    except Exception as e:
        logging.error(f"File serving error: {str(e)}")
        return jsonify({'error': f'Failed to serve file: {str(e)}'}), 500

@analysis_bp.route('/analyze/<session_id>/gene/<gene_name>', methods=['GET'])
def get_gene_expression(session_id, gene_name):
    """Get expression data for a specific gene"""
    try:
        if session_id not in analysis_results:
            return jsonify({'error': 'No results found for this session'}), 404
        
        processor = analysis_results[session_id]['processor']
        gene_data = processor.get_gene_expression(gene_name)
        
        if gene_data is None:
            return jsonify({'error': f'Gene {gene_name} not found in dataset'}), 404
        
        return jsonify(gene_data)
        
    except Exception as e:
        logging.error(f"Gene expression error: {str(e)}")
        return jsonify({'error': f'Failed to retrieve gene expression: {str(e)}'}), 500