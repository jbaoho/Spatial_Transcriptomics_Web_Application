import os
import re
import logging
import numpy as np
import pandas as pd
import anndata
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.decomposition import PCA

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")


# ---------- 基因名处理 ----------
clean_gene = lambda g: re.sub(r"\.\d+$", "", g).upper()

def process_single_h5ad(h5ad_file, out_dir, HVG_K=300):
    os.makedirs(out_dir, exist_ok=True)

    # 读取 h5ad
    adata = anndata.read_h5ad(h5ad_file)
    X = adata.X.toarray() if hasattr(adata.X, "toarray") else adata.X
    genes = np.array([clean_gene(g) for g in adata.var_names])

    df = pd.DataFrame(X, columns=genes)
    df = df.loc[:, ~df.columns.duplicated()]  # 去掉重复基因
    logging.info(f"Data loaded: {df.shape[0]} spots × {df.shape[1]} genes")

    # 保存基因名
    gene_file = os.path.join(out_dir, "gene_names.txt")
    with open(gene_file, "w") as f:
        f.write("\n".join(df.columns))
    logging.info(f"Saved gene names → {gene_file}")


    # ---------- 1. QC 分析 ----------
    # 每个 spot 的总表达量
    lib_size = df.sum(axis=1)
    detected_genes = (df > 0).sum(axis=1)

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    sns.histplot(lib_size, bins=50, ax=axes[0], color="steelblue")
    axes[0].set_title("Library Size per Spot")
    sns.histplot(detected_genes, bins=50, ax=axes[1], color="salmon")
    axes[1].set_title("Detected Genes per Spot")
    qc_file = os.path.join(out_dir, "qc_distribution.png")
    plt.tight_layout()
    plt.savefig(qc_file, dpi=300)
    plt.close()
    logging.info(f"Saved QC plots → {qc_file}")


    # ---------- 2. HVG 统计 ----------
    log_expr = np.log1p(df.values)
    gene_vars = log_expr.var(axis=0)
    topk_idx = np.argsort(gene_vars)[::-1][:HVG_K]
    hvg_genes = df.columns[topk_idx]

    # 方差分布图
    plt.figure(figsize=(8, 5))
    sns.histplot(gene_vars, bins=50, color="gray")
    plt.axvline(np.sort(gene_vars)[-HVG_K], color="red", linestyle="--", label=f"Top {HVG_K}")
    plt.legend()
    plt.title("Gene Variance Distribution (log1p)")
    var_file = os.path.join(out_dir, "hvg_variance.png")
    plt.savefig(var_file, dpi=300)
    plt.close()
    logging.info(f"Saved HVG variance plot → {var_file}")

    # PCA 可视化（基于 HVG）
    pca = PCA(n_components=2)
    pca_coords = pca.fit_transform(df[hvg_genes].values)
    plt.figure(figsize=(6, 6))
    plt.scatter(pca_coords[:, 0], pca_coords[:, 1], s=10, alpha=0.7)
    plt.title(f"PCA on Top {HVG_K} HVGs")
    plt.xlabel("PC1")
    plt.ylabel("PC2")
    pca_file = os.path.join(out_dir, "pca_hvg.png")
    plt.savefig(pca_file, dpi=300)
    plt.close()
    logging.info(f"Saved PCA plot → {pca_file}")


    # ---------- 5. 空间可视化 ----------
    if "spatial" in adata.obsm.keys():  # 如果有空间坐标
        coords = adata.obsm["spatial"]
        example_gene = hvg_genes[0]  # 选第一个 HVG 画图
        expr = df[example_gene].values

        plt.figure(figsize=(6, 6))
        plt.scatter(coords[:, 0], coords[:, 1], c=expr, cmap="viridis", s=15)
        plt.gca().invert_yaxis()
        plt.colorbar(label=f"Expression of {example_gene}")
        plt.title(f"Spatial Expression: {example_gene}")
        spatial_file = os.path.join(out_dir, "spatial_expression.png")
        plt.savefig(spatial_file, dpi=300)
        plt.close()
        logging.info(f"Saved spatial plot → {spatial_file}")
    else:
        logging.warning("No spatial coordinates found in adata.obsm['spatial'].")


if __name__ == "__main__":
    # 示例调用
    h5ad_file = "./data/SPA101.h5ad"
    out_dir = "./analysis_output"
    process_single_h5ad(h5ad_file, out_dir, HVG_K=300)
