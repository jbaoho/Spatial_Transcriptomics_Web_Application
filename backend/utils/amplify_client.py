import requests
import json
import logging
import os
from typing import Dict, Any, Optional, List

class AmplifyAPIClient:
    def __init__(self, api_url: str = None, api_key: str = None):
        # Default to Vanderbilt AI API (matching TypeScript reference)
        # Support both old and new environment variable names
        self.base_url = (
            api_url or 
            os.getenv('AMPLIFY_BASE_URL') or 
            os.getenv('AMPLIFY_API_URL', 'https://prod-api.vanderbilt.ai').replace('/chat', '')
        )
        self.api_key = api_key or os.getenv('AMPLIFY_API_KEY') or os.getenv('AMPLIFY_TOKEN')
        
        # Flag to determine if we should use real API or mock
        self.use_real_api = bool(self.api_key)
        
        self.session = requests.Session()
        
        # Set up headers (matching TypeScript implementation)
        if self.api_key:
            self.session.headers.update({
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            })
        
        logging.info(f"AmplifyAPIClient initialized: real_api={self.use_real_api}, base_url={self.base_url}")
    
    def get_default_model_id(self) -> str:
        """Get the default model ID from available models"""
        try:
            if not self.use_real_api:
                return "gpt-4o"
            
            # Try to get explicit model from environment
            explicit_model = os.getenv('AMPLIFY_MODEL_ID_COMPLETIONS', '').strip()
            if explicit_model:
                return explicit_model
            
            # Get available models
            models = self.list_models()
            if models and 'data' in models:
                data = models['data']
                # Try different model selection strategies (matching TypeScript)
                model_id = (
                    data.get('default', {}).get('id') or
                    (data.get('advanced', [{}])[0] if data.get('advanced') else {}).get('id') or
                    (data.get('models', [{}])[0] if data.get('models') else {}).get('id')
                )
                return model_id or "gpt-4o"
                
        except Exception as e:
            logging.warning(f"Could not get default model ID: {e}")
        
        return "gpt-4o"
    
    def list_models(self) -> Dict[str, Any]:
        """List available models from Amplify API"""
        if not self.use_real_api:
            return {
                'data': {
                    'default': {'id': 'gpt-4o'},
                    'models': [{'id': 'gpt-4o'}, {'id': 'claude-3-sonnet'}]
                }
            }
        
        try:
            logging.info(f"Calling {self.base_url}/available_models")
            response = self.session.get(f"{self.base_url}/available_models", timeout=30)
            
            logging.info(f"Models API Response Status: {response.status_code}")
            
            if response.status_code == 200:
                return response.json()
            else:
                error_text = response.text
                logging.error(f"Models API Error: {response.status_code} {error_text}")
                raise Exception(f"Models API Error {response.status_code}: {error_text}")
                
        except Exception as e:
            logging.error(f"Failed to list models: {e}")
            raise
    
    def amplify_chat(self, messages: List[Dict[str, str]], data_sources: List[str] = None, 
                    model_id: str = None, temperature: float = 0.2, max_tokens: int = 1200,
                    rag_only: bool = False, skip_rag: bool = False, assistant_id: str = "") -> Dict[str, Any]:
        """
        Send chat messages to Amplify API (matching TypeScript amplifyChat function)
        
        Args:
            messages: List of chat messages with 'role' and 'content' keys
            data_sources: List of data source IDs for RAG
            model_id: Model ID to use (defaults to auto-detected)
            temperature: Sampling temperature
            max_tokens: Maximum tokens in response
            rag_only: Use only RAG without model completion
            skip_rag: Skip RAG and use only model
            assistant_id: Assistant ID if using specific assistant
        """
        if not model_id:
            model_id = self.get_default_model_id()
        
        # Build payload matching TypeScript implementation
        payload = {
            "data": {
                "temperature": temperature,
                "max_tokens": max_tokens,
                "dataSources": data_sources or [],
                "messages": messages,
                "options": {
                    "ragOnly": rag_only,
                    "skipRag": skip_rag,
                    "model": {"id": model_id},
                    "prompt": messages[-1]["content"] if messages else "",
                    "assistantId": assistant_id
                }
            }
        }
        
        try:
            response = self.session.post(
                f"{self.base_url}/chat", 
                json=payload, 
                timeout=120
            )
            
            # Log response details for debugging
            logging.info(f"API Response Status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                logging.info(f"Chat API Response JSON: {result}")
                return result
            else:
                # Handle error responses
                error_text = response.text
                logging.error(f"API Error: {response.status_code} {error_text}")
                raise Exception(f"API Error {response.status_code}: {error_text}")
            
        except Exception as e:
            logging.error(f"Amplify chat API call failed: {e}")
            raise
    
    def chat_with_context(self, message: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Send a chat message with analysis context to Amplify API"""
        try:
            # Use mock implementation if real API not configured
            if not self.use_real_api:
                logging.info("Using mock Amplify API (no credentials configured)")
                return self._mock_amplify_response(message, context)
            
            # Build messages array for chat
            system_message = {
                "role": "system",
                "content": self._get_system_prompt()
            }
            
            # Add context information to system message if available
            if context:
                context_info = self._build_context_string(context)
                system_message["content"] += f"\n\nCurrent Analysis Context:\n{context_info}"
            
            user_message = {
                "role": "user", 
                "content": message
            }
            
            messages = [system_message, user_message]
            
            # Get data sources from context if available
            data_sources = []
            if context.get('file_info', {}).get('session_id'):
                data_sources.append(context['file_info']['session_id'])
            
            logging.info(f"Calling Amplify API at {self.base_url}/chat")
            
            # Call the real API
            api_response = self.amplify_chat(
                messages=messages,
                data_sources=data_sources,
                temperature=0.7,  # Slightly higher for more creative responses
                max_tokens=1500
            )
            
            # Extract response from API result
            if isinstance(api_response, dict):
                response_text = (
                    api_response.get('data') or  # Actual response text is in 'data' field
                    api_response.get('response') or 
                    api_response.get('data', {}).get('response') or
                    api_response.get('message') or
                    'No response from API'
                )
            else:
                # Handle case where api_response is not a dict
                response_text = str(api_response)
            
            return {
                'response': response_text,
                'error': False,
                'context_used': True,
                'api_used': 'real',
                'model_used': self.get_default_model_id()
            }
            
        except requests.exceptions.RequestException as e:
            logging.error(f"Amplify API request failed: {str(e)}")
            logging.info("Falling back to mock implementation")
            return self._mock_amplify_response(message, context)
            
        except Exception as e:
            logging.error(f"Error communicating with Amplify API: {str(e)}")
            return {
                'response': f"I'm sorry, I'm experiencing technical difficulties. Error: {str(e)}",
                'error': True
            }
    
    def _build_context_string(self, context: Dict[str, Any]) -> str:
        """Build a readable context string from analysis results"""
        parts = []
        
        file_info = context.get('file_info', {})
        if file_info:
            parts.append(f"Dataset: {file_info.get('filename', 'Unknown')} ({file_info.get('n_spots', 'N/A')} spots, {file_info.get('n_genes', 'N/A')} genes)")
        
        stats = context.get('stats', {})
        if 'qc' in stats:
            qc = stats['qc']
            parts.append(f"QC: Mean library size {qc.get('lib_size_mean', 0):.0f}, Mean genes detected {qc.get('detected_genes_mean', 0):.0f}")
        
        if 'hvg' in stats:
            hvg = stats['hvg']
            top_gene = hvg.get('top_hvg_gene', 'N/A')
            parts.append(f"HVG: Top gene is {top_gene}")
        
        if 'pca' in stats:
            pca = stats['pca']
            var_explained = pca.get('total_variance_explained', 0)
            parts.append(f"PCA: {var_explained:.1%} variance explained by PC1-PC2")
        
        if 'spatial' in stats:
            spatial = stats['spatial']
            if spatial.get('has_spatial_data', False):
                parts.append("Spatial coordinates available")
        
        return "\n".join(parts) if parts else "No analysis context available"
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for the chatbot"""
        return """You are an expert bioinformatics assistant specializing in spatial transcriptomics analysis. 
        You have access to the results of a spatial transcriptomics analysis including:
        - Quality control metrics (library size, detected genes per spot)
        - Highly variable gene (HVG) analysis 
        - Principal component analysis (PCA)
        - Spatial expression visualization (if available)
        
        You can answer questions about:
        - Interpretation of QC metrics and what they mean for data quality
        - Highly variable genes and their biological significance
        - PCA results and dimensionality reduction interpretation
        - Spatial expression patterns and tissue organization
        - General spatial transcriptomics methodology and best practices
        
        Always provide scientifically accurate information and relate your answers to the specific analysis results when available."""
    
    def _mock_amplify_response(self, message: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Mock response for development/testing purposes"""
        # Simple keyword-based responses for demonstration
        message_lower = message.lower()
        
        file_info = context.get('file_info', {})
        qc_stats = context.get('stats', {}).get('qc', {})
        hvg_stats = context.get('stats', {}).get('hvg', {})
        pca_stats = context.get('stats', {}).get('pca', {})
        spatial_stats = context.get('stats', {}).get('spatial', {})
        
        if any(word in message_lower for word in ['quality', 'qc', 'library size', 'detected genes']):
            response = f"""Based on your QC analysis:
            
**Library Size Statistics:**
- Mean: {qc_stats.get('lib_size_mean', 0):.0f}
- Median: {qc_stats.get('lib_size_median', 0):.0f}
- Standard deviation: {qc_stats.get('lib_size_std', 0):.0f}

**Detected Genes per Spot:**
- Mean: {qc_stats.get('detected_genes_mean', 0):.0f}
- Median: {qc_stats.get('detected_genes_median', 0):.0f}

Your data shows {file_info.get('n_spots', 'N/A')} spots with {file_info.get('n_genes', 'N/A')} total genes. The QC metrics suggest {'good' if qc_stats.get('lib_size_mean', 0) > 1000 else 'variable'} data quality based on library size distribution."""
            
        elif any(word in message_lower for word in ['hvg', 'highly variable', 'variable genes', 'top genes']):
            top_genes = hvg_stats.get('hvg_list', [])[:5]
            response = f"""**Highly Variable Gene Analysis:**

- Selected top {file_info.get('hvg_k', 300)} HVGs from {file_info.get('n_genes', 'N/A')} total genes
- Top HVG: {hvg_stats.get('top_hvg_gene', 'N/A')}
- Variance threshold: {hvg_stats.get('variance_threshold', 0):.4f}

**Top 5 HVGs:** {', '.join(top_genes) if top_genes else 'N/A'}

These highly variable genes are likely important for distinguishing different cell types or tissue regions in your spatial data."""
            
        elif any(word in message_lower for word in ['pca', 'principal component', 'dimensionality', 'variance explained']):
            var_explained = pca_stats.get('total_variance_explained', 0)
            explained_ratio = pca_stats.get('explained_variance_ratio', [0, 0])
            response = f"""**PCA Analysis Results:**

- Total variance explained by PC1 & PC2: {var_explained:.1%}
- PC1 explains: {explained_ratio[0]:.1%} of variance
- PC2 explains: {explained_ratio[1]:.1%} of variance

{'Good dimensionality reduction - the first two components capture substantial variance.' if var_explained > 0.3 else 'Consider examining additional principal components as PC1-PC2 explain limited variance.'}"""
            
        elif any(word in message_lower for word in ['spatial', 'expression pattern', 'tissue', 'coordinates']):
            if spatial_stats.get('has_spatial_data', False):
                example_gene = spatial_stats.get('example_gene', 'N/A')
                expr_range = spatial_stats.get('expression_range', {})
                response = f"""**Spatial Analysis:**

Your data includes spatial coordinates! 

- Example visualization: {example_gene}
- Expression range: {expr_range.get('min', 0):.2f} - {expr_range.get('max', 0):.2f}
- Mean expression: {expr_range.get('mean', 0):.2f}

The spatial plot shows how {example_gene} is distributed across your tissue section. Look for patterns that might correspond to anatomical structures or cell type distributions."""
            else:
                response = "Your dataset doesn't include spatial coordinate information. This analysis focuses on the transcriptomic aspects without spatial context."
                
        elif any(word in message_lower for word in ['help', 'what can', 'how to']):
            response = """I can help you understand your spatial transcriptomics analysis! Ask me about:

🔬 **Quality Control**: Library sizes, gene detection rates, data quality assessment
🧬 **Gene Analysis**: Highly variable genes, specific gene expression, top genes
📊 **PCA Results**: Dimensionality reduction, variance explained, sample clustering  
🗺️ **Spatial Patterns**: Tissue organization, expression patterns, spatial context
📈 **Methodology**: Analysis interpretation, next steps, best practices

Just ask a question about any aspect of your results!"""
            
        else:
            response = f"""I understand you're asking about your spatial transcriptomics analysis of {file_info.get('filename', 'your data')}. 

Your dataset contains:
- {file_info.get('n_spots', 'N/A')} spots
- {file_info.get('n_genes', 'N/A')} genes  
- {'Spatial coordinates available' if spatial_stats.get('has_spatial_data', False) else 'No spatial coordinates'}

Could you be more specific about what aspect you'd like to explore? I can discuss quality control, highly variable genes, PCA results, or spatial patterns."""
        
        return {
            'response': response,
            'error': False,
            'context_used': True,
            'api_used': 'mock'
        }