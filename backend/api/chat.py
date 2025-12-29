from flask import Blueprint, request, jsonify
import logging
import traceback
from utils.amplify_client import AmplifyAPIClient
from api.analysis import analysis_results

chat_bp = Blueprint('chat', __name__)
amplify_client = AmplifyAPIClient()

@chat_bp.route('/chat/<session_id>', methods=['POST'])
def chat_with_bot(session_id):
    """Handle chat messages with analysis context"""
    try:
        if not request.is_json:
            return jsonify({'error': 'Request must be JSON'}), 400
        
        message = request.json.get('message', '')
        if not message.strip():
            return jsonify({'error': 'Message cannot be empty'}), 400
        
        # Get analysis context if available
        context = {}
        if session_id in analysis_results:
            results = analysis_results[session_id]['results']
            processor = analysis_results[session_id]['processor']
            
            context = {
                'file_info': results.get('file_info', {}),
                'stats': results.get('stats', {}),
                'files': results.get('files', {})
            }
            
            # Add summary if processor has the method
            if hasattr(processor, 'get_analysis_summary'):
                try:
                    context['summary'] = processor.get_analysis_summary()
                except Exception:
                    # If summary fails, continue without it
                    pass
        
        # Send to Amplify API
        response = amplify_client.chat_with_context(message, context)
        
        return jsonify({
            'response': response.get('response', 'Sorry, I could not process your request.'),
            'error': response.get('error', False),
            'has_context': len(context) > 0,
            'session_id': session_id
        })
        
    except Exception as e:
        logging.error(f"Chat error: {str(e)}\n{traceback.format_exc()}")
        return jsonify({
            'response': 'I apologize, but I encountered an error while processing your request.',
            'error': True
        }), 500

@chat_bp.route('/chat/<session_id>/context', methods=['GET'])
def get_chat_context(session_id):
    """Get available context for chat"""
    try:
        if session_id not in analysis_results:
            return jsonify({
                'has_context': False,
                'message': 'No analysis results available for context'
            })
        
        results = analysis_results[session_id]['results']
        processor = analysis_results[session_id]['processor']
        
        context_summary = {
            'has_context': True,
            'file_info': results.get('file_info', {}),
            'available_analyses': {
                'quality_control': 'qc' in results.get('stats', {}),
                'hvg_analysis': 'hvg' in results.get('stats', {}),
                'pca_analysis': 'pca' in results.get('stats', {}),
                'spatial_analysis': 'spatial' in results.get('stats', {})
            },
            'top_genes': results.get('stats', {}).get('hvg', {}).get('hvg_list', [])[:10]
        }
        
        return jsonify(context_summary)
        
    except Exception as e:
        logging.error(f"Context retrieval error: {str(e)}")
        return jsonify({'error': f'Failed to retrieve context: {str(e)}'}), 500

@chat_bp.route('/chat/help', methods=['GET'])
def get_chat_help():
    """Get help information for the chat interface"""
    help_info = {
        'available_topics': [
            {
                'topic': 'Quality Control',
                'keywords': ['quality', 'qc', 'library size', 'detected genes'],
                'description': 'Ask about data quality metrics and filtering'
            },
            {
                'topic': 'Highly Variable Genes',
                'keywords': ['hvg', 'highly variable', 'variable genes', 'top genes'],
                'description': 'Learn about the most variable genes in your dataset'
            },
            {
                'topic': 'PCA Analysis', 
                'keywords': ['pca', 'principal component', 'variance explained'],
                'description': 'Understand dimensionality reduction results'
            },
            {
                'topic': 'Spatial Analysis',
                'keywords': ['spatial', 'expression pattern', 'tissue'],
                'description': 'Explore spatial expression patterns (if available)'
            },
            {
                'topic': 'Gene Expression',
                'keywords': ['gene expression', 'specific gene', 'expression level'],
                'description': 'Query expression levels of specific genes'
            }
        ],
        'example_questions': [
            "What do my QC metrics tell me about data quality?",
            "Which are the top highly variable genes?",
            "How much variance do the first two PCA components explain?",
            "Does my data have spatial coordinates?",
            "What is the expression pattern of gene X?"
        ]
    }
    
    return jsonify(help_info)