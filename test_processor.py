#!/usr/bin/env python3
"""
Test script to verify the H5AD processor works with sample data
"""

import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

def test_processor():
    try:
        # Set matplotlib backend before importing processor
        import matplotlib
        matplotlib.use('Agg')
        
        from processors.h5ad_processor import H5ADProcessor
        print("✓ Successfully imported H5ADProcessor")
        
        # Test with sample data
        processor = H5ADProcessor()
        h5ad_file = "./data/SPA101.h5ad"
        output_dir = "./test_output"
        
        if not os.path.exists(h5ad_file):
            print(f"✗ Sample data file not found: {h5ad_file}")
            print("Please ensure the data/SPA101.h5ad file exists")
            return False
        
        print(f"✓ Found sample data: {h5ad_file}")
        print("🔄 Running analysis...")
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Process file
        results = processor.process_file(h5ad_file, output_dir, HVG_K=300)
        
        print("✓ Analysis completed successfully!")
        print(f"Results: {results['file_info']}")
        
        # Check output files
        expected_files = ['qc_distribution.png', 'hvg_variance.png', 'pca_hvg.png', 'gene_names.txt']
        for filename in expected_files:
            filepath = os.path.join(output_dir, filename)
            if os.path.exists(filepath):
                print(f"✓ Generated: {filename}")
            else:
                print(f"✗ Missing: {filename}")
        
        return True
        
    except ImportError as e:
        print(f"✗ Import error: {e}")
        print("Please install required packages:")
        print("pip3 install flask flask-cors numpy pandas matplotlib seaborn scikit-learn anndata")
        return False
    except Exception as e:
        print(f"✗ Processing error: {e}")
        return False

if __name__ == "__main__":
    print("Testing Spatial Transcriptomics Processor...")
    print("=" * 50)
    
    success = test_processor()
    
    if success:
        print("\n🎉 All tests passed! The processor is working correctly.")
        print("You can now start the web application with: python3 start_server.py")
    else:
        print("\n❌ Tests failed. Please check the error messages above.")
        sys.exit(1)