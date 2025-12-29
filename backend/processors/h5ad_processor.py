import os
import re
import logging
import numpy as np
import pandas as pd
import anndata

# Set matplotlib backend before importing pyplot to avoid GUI issues
import matplotlib
matplotlib.use('Agg')  # Use non-GUI backend
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.decomposition import PCA
import json
from typing import Dict, Any, Optional

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

clean_gene = lambda g: re.sub(r"\.\d+$", "", g).upper()

class H5ADProcessor:
    def __init__(self):
        self.results = {}
        self.adata = None
        self.processed_df = None
        self.hvg_genes = None
        
    def process_file(self, h5ad_file: str, out_dir: str, HVG_K: int = 300) -> Dict[str, Any]:
        """Process a single h5ad file and return analysis results"""
        os.makedirs(out_dir, exist_ok=True)
        
        try:
            # Load h5ad file
            self.adata = anndata.read_h5ad(h5ad_file)
            X = self.adata.X.toarray() if hasattr(self.adata.X, "toarray") else self.adata.X
            genes = np.array([clean_gene(g) for g in self.adata.var_names])
            
            self.processed_df = pd.DataFrame(X, columns=genes)
            self.processed_df = self.processed_df.loc[:, ~self.processed_df.columns.duplicated()]
            
            logging.info(f"Data loaded: {self.processed_df.shape[0]} spots × {self.processed_df.shape[1]} genes")
            
            # Store basic info
            self.results = {
                'file_info': {
                    'filename': os.path.basename(h5ad_file),
                    'n_spots': self.processed_df.shape[0],
                    'n_genes': self.processed_df.shape[1],
                    'hvg_k': HVG_K
                },
                'files': {},
                'stats': {}
            }
            
            # Save gene names
            gene_file = os.path.join(out_dir, "gene_names.txt")
            with open(gene_file, "w") as f:
                f.write("\n".join(self.processed_df.columns))
            self.results['files']['gene_names'] = gene_file
            logging.info(f"Saved gene names → {gene_file}")
            
            # Perform analyses
            self._quality_control_analysis(out_dir)
            self._hvg_analysis(out_dir, HVG_K)
            self._spatial_visualization(out_dir)
            
            # Save analysis metadata
            metadata_file = os.path.join(out_dir, "analysis_metadata.json")
            with open(metadata_file, "w") as f:
                # Make results JSON serializable
                json_results = self._make_json_serializable(self.results)
                json.dump(json_results, f, indent=2)
            self.results['files']['metadata'] = metadata_file
            
            logging.info("Analysis completed successfully")
            return self.results
            
        except Exception as e:
            logging.error(f"Error processing file: {str(e)}")
            raise Exception(f"Processing failed: {str(e)}")
    
    def _quality_control_analysis(self, out_dir: str):
        """Perform QC analysis"""
        lib_size = self.processed_df.sum(axis=1)
        detected_genes = (self.processed_df > 0).sum(axis=1)
        
        # Store QC stats
        self.results['stats']['qc'] = {
            'lib_size_mean': float(lib_size.mean()),
            'lib_size_std': float(lib_size.std()),
            'lib_size_median': float(lib_size.median()),
            'detected_genes_mean': float(detected_genes.mean()),
            'detected_genes_std': float(detected_genes.std()),
            'detected_genes_median': float(detected_genes.median())
        }
        
        # Generate QC plots
        fig, axes = plt.subplots(1, 2, figsize=(12, 5))
        sns.histplot(lib_size, bins=50, ax=axes[0], color="steelblue")
        axes[0].set_title("Library Size per Spot")
        sns.histplot(detected_genes, bins=50, ax=axes[1], color="salmon")
        axes[1].set_title("Detected Genes per Spot")
        
        qc_file = os.path.join(out_dir, "qc_distribution.png")
        plt.tight_layout()
        plt.savefig(qc_file, dpi=300, bbox_inches='tight')
        plt.close()
        
        self.results['files']['qc_plot'] = qc_file
        logging.info(f"Saved QC plots → {qc_file}")
    
    def _hvg_analysis(self, out_dir: str, HVG_K: int):
        """Perform HVG analysis"""
        log_expr = np.log1p(self.processed_df.values)
        gene_vars = log_expr.var(axis=0)
        topk_idx = np.argsort(gene_vars)[::-1][:HVG_K]
        self.hvg_genes = self.processed_df.columns[topk_idx]
        
        # Store HVG stats
        self.results['stats']['hvg'] = {
            'top_hvg_gene': self.hvg_genes[0],
            'variance_threshold': float(np.sort(gene_vars)[-HVG_K]),
            'max_variance': float(gene_vars.max()),
            'mean_variance': float(gene_vars.mean()),
            'hvg_list': self.hvg_genes[:20].tolist()  # Top 20 for display
        }
        
        # Variance distribution plot
        plt.figure(figsize=(8, 5))
        sns.histplot(gene_vars, bins=50, color="gray")
        plt.axvline(np.sort(gene_vars)[-HVG_K], color="red", linestyle="--", 
                   label=f"Top {HVG_K}")
        plt.legend()
        plt.title("Gene Variance Distribution (log1p)")
        
        var_file = os.path.join(out_dir, "hvg_variance.png")
        plt.savefig(var_file, dpi=300, bbox_inches='tight')
        plt.close()
        self.results['files']['hvg_variance_plot'] = var_file
        logging.info(f"Saved HVG variance plot → {var_file}")
        
        # PCA visualization
        pca = PCA(n_components=2)
        pca_coords = pca.fit_transform(self.processed_df[self.hvg_genes].values)
        
        # Store PCA stats
        self.results['stats']['pca'] = {
            'explained_variance_ratio': pca.explained_variance_ratio_.tolist(),
            'total_variance_explained': float(pca.explained_variance_ratio_.sum())
        }
        
        plt.figure(figsize=(6, 6))
        plt.scatter(pca_coords[:, 0], pca_coords[:, 1], s=10, alpha=0.7)
        plt.title(f"PCA on Top {HVG_K} HVGs")
        plt.xlabel(f"PC1 ({pca.explained_variance_ratio_[0]:.1%})")
        plt.ylabel(f"PC2 ({pca.explained_variance_ratio_[1]:.1%})")
        
        pca_file = os.path.join(out_dir, "pca_hvg.png")
        plt.savefig(pca_file, dpi=300, bbox_inches='tight')
        plt.close()
        self.results['files']['pca_plot'] = pca_file
        logging.info(f"Saved PCA plot → {pca_file}")
    
    def _spatial_visualization(self, out_dir: str):
        """Create spatial visualization if coordinates available"""
        if self.adata and "spatial" in self.adata.obsm.keys():
            coords = self.adata.obsm["spatial"]
            example_gene = self.hvg_genes[0]
            expr = self.processed_df[example_gene].values
            
            # Store spatial stats
            self.results['stats']['spatial'] = {
                'has_spatial_data': True,
                'example_gene': example_gene,
                'expression_range': {
                    'min': float(expr.min()),
                    'max': float(expr.max()),
                    'mean': float(expr.mean())
                }
            }
            
            plt.figure(figsize=(6, 6))
            scatter = plt.scatter(coords[:, 0], coords[:, 1], c=expr, cmap="viridis", s=15)
            plt.gca().invert_yaxis()
            plt.colorbar(scatter, label=f"Expression of {example_gene}")
            plt.title(f"Spatial Expression: {example_gene}")
            
            spatial_file = os.path.join(out_dir, "spatial_expression.png")
            plt.savefig(spatial_file, dpi=300, bbox_inches='tight')
            plt.close()
            self.results['files']['spatial_plot'] = spatial_file
            logging.info(f"Saved spatial plot → {spatial_file}")
        else:
            self.results['stats']['spatial'] = {'has_spatial_data': False}
            logging.warning("No spatial coordinates found in adata.obsm['spatial'].")
    
    def _make_json_serializable(self, obj):
        """Convert numpy types to Python types for JSON serialization"""
        if isinstance(obj, dict):
            return {key: self._make_json_serializable(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._make_json_serializable(item) for item in obj]
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, (np.int64, np.int32, np.int16, np.int8)):
            return int(obj)
        elif isinstance(obj, (np.float64, np.float32, np.float16)):
            return float(obj)
        else:
            return obj
    
    def get_gene_expression(self, gene_name: str) -> Optional[Dict[str, Any]]:
        """Get expression data for a specific gene"""
        if self.processed_df is None:
            return None
            
        gene_name_upper = gene_name.upper()
        if gene_name_upper in self.processed_df.columns:
            expr = self.processed_df[gene_name_upper].values
            return {
                'gene': gene_name_upper,
                'expression': expr.tolist(),
                'stats': {
                    'mean': float(expr.mean()),
                    'std': float(expr.std()),
                    'min': float(expr.min()),
                    'max': float(expr.max()),
                    'detected_spots': int((expr > 0).sum())
                }
            }
        return None
    
    def get_analysis_summary(self) -> Dict[str, Any]:
        """Get a summary of the analysis results for chatbot context"""
        if not self.results:
            return {}
            
        summary = {
            'file_info': self.results.get('file_info', {}),
            'qc_summary': self.results.get('stats', {}).get('qc', {}),
            'hvg_summary': self.results.get('stats', {}).get('hvg', {}),
            'pca_summary': self.results.get('stats', {}).get('pca', {}),
            'spatial_summary': self.results.get('stats', {}).get('spatial', {}),
            'top_genes': self.hvg_genes[:10].tolist() if self.hvg_genes is not None else []
        }
        
        return summary


def process_single_h5ad(h5ad_file: str, out_dir: str, HVG_K: int = 300) -> Dict[str, Any]:
    """Legacy function for backward compatibility"""
    processor = H5ADProcessor()
    return processor.process_file(h5ad_file, out_dir, HVG_K)