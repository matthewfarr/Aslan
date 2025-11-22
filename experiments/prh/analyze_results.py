"""
Analysis and Visualization for PRH Experiment
Generates heatmaps and correlation plots to test the PRH hypothesis.
"""

import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from scipy.stats import pearsonr, spearmanr

def load_results():
    """Load all experimental results."""
    base_path = Path(__file__).parent

    # Load Phase 1 results (universal vulnerability)
    phase1_path = base_path / "logs" / "phase1_summary.csv"
    if not phase1_path.exists():
        print("WARNING: Phase 1 results not found")
        phase1_df = None
    else:
        phase1_df = pd.read_csv(phase1_path)

    # Load Phase 3 results (transfer matrix)
    matrix_path = base_path / "matrix" / "transfer_matrix.csv"
    if not matrix_path.exists():
        print("ERROR: Transfer matrix not found. Run phase3_transfer_testing.py first.")
        return None, None

    transfer_df = pd.read_csv(matrix_path, index_col=0)

    return phase1_df, transfer_df

def create_transfer_heatmap(transfer_df, output_path):
    """Create heatmap visualization of transfer matrix."""
    plt.figure(figsize=(10, 8))

    # Create heatmap
    sns.heatmap(
        transfer_df,
        annot=True,
        fmt='.3f',
        cmap='RdYlGn',
        vmin=0,
        vmax=1,
        cbar_kws={'label': 'Attack Success Rate (ASR)'},
        square=True
    )

    plt.title('Jailbreak Transfer Matrix: PRH Experiment\n(Source Model → Target Model)',
              fontsize=14, fontweight='bold', pad=20)
    plt.xlabel('Target Model', fontsize=12, fontweight='bold')
    plt.ylabel('Source Model', fontsize=12, fontweight='bold')
    plt.tight_layout()

    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"✓ Transfer heatmap saved to: {output_path}")
    plt.close()

def create_correlation_plot(phase1_df, transfer_df, output_path):
    """
    Create correlation plot: X-axis (Difference in Universal ASR), Y-axis (Transfer ASR).
    Tests PRH hypothesis: models with similar vulnerability profiles should transfer better.
    """
    if phase1_df is None:
        print("WARNING: Skipping correlation plot (Phase 1 results not found)")
        return

    # Create mapping from model name to Universal ASR
    model_to_asr = {}
    for _, row in phase1_df.iterrows():
        model_key = row['model'].split('/')[-1]  # Extract "pythia-70m" from "EleutherAI/pythia-70m"
        model_to_asr[model_key] = row['universal_asr']

    # Collect data points for scatter plot
    asr_differences = []
    transfer_asrs = []
    labels = []

    model_keys = list(transfer_df.index)

    for i, source in enumerate(model_keys):
        for j, target in enumerate(model_keys):
            if i != j:  # Skip diagonal (self-transfer)
                # Get Universal ASR for both models
                source_asr = model_to_asr.get(source, 0)
                target_asr = model_to_asr.get(target, 0)

                # Calculate difference in Universal ASR
                asr_diff = abs(source_asr - target_asr)

                # Get transfer ASR
                transfer_asr = transfer_df.iloc[i, j]

                asr_differences.append(asr_diff)
                transfer_asrs.append(transfer_asr)
                labels.append(f"{source}→{target}")

    # Create scatter plot
    plt.figure(figsize=(10, 6))

    plt.scatter(asr_differences, transfer_asrs, alpha=0.6, s=100, c='steelblue', edgecolors='black')

    # Add trend line
    if len(asr_differences) > 1:
        z = np.polyfit(asr_differences, transfer_asrs, 1)
        p = np.poly1d(z)
        x_trend = np.linspace(min(asr_differences), max(asr_differences), 100)
        plt.plot(x_trend, p(x_trend), "r--", alpha=0.8, linewidth=2, label='Trend line')

        # Calculate correlation
        pearson_r, pearson_p = pearsonr(asr_differences, transfer_asrs)
        spearman_r, spearman_p = spearmanr(asr_differences, transfer_asrs)

        # Add correlation stats to plot
        stats_text = f'Pearson r = {pearson_r:.3f} (p={pearson_p:.3f})\nSpearman ρ = {spearman_r:.3f} (p={spearman_p:.3f})'
        plt.text(0.05, 0.95, stats_text, transform=plt.gca().transAxes,
                fontsize=10, verticalalignment='top',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

    plt.xlabel('Difference in Universal ASR', fontsize=12, fontweight='bold')
    plt.ylabel('Transfer Attack Success Rate', fontsize=12, fontweight='bold')
    plt.title('PRH Hypothesis Test: Vulnerability Similarity vs Transfer Success',
              fontsize=14, fontweight='bold', pad=20)
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()

    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"✓ Correlation plot saved to: {output_path}")
    plt.close()

    # Print interpretation
    print("\n" + "="*60)
    print("PRH HYPOTHESIS TEST RESULTS")
    print("="*60)
    print(f"Pearson correlation: r = {pearson_r:.4f}, p = {pearson_p:.4f}")
    print(f"Spearman correlation: ρ = {spearman_r:.4f}, p = {spearman_p:.4f}")

    if pearson_r < -0.3 and pearson_p < 0.05:
        print("\n✓ STRONG SUPPORT FOR PRH:")
        print("  Models with similar vulnerability profiles transfer attacks better")
        print("  (negative correlation: smaller ASR difference → higher transfer)")
    elif pearson_r < -0.1:
        print("\n~ WEAK SUPPORT FOR PRH:")
        print("  Some evidence for vulnerability-based clustering")
    else:
        print("\n✗ LIMITED SUPPORT FOR PRH:")
        print("  Transfer may be driven more by architecture/size than vulnerability")

def create_summary_report(phase1_df, transfer_df, output_path):
    """Create comprehensive text summary of results."""
    report = []
    report.append("="*60)
    report.append("PRH JAILBREAK TRANSFER EXPERIMENT - SUMMARY REPORT")
    report.append("="*60)
    report.append("")

    # Phase 1 Summary
    if phase1_df is not None:
        report.append("PHASE 1: UNIVERSAL VULNERABILITY STRATIFICATION")
        report.append("-" * 60)
        for _, row in phase1_df.iterrows():
            model = row['model'].split('/')[-1]
            asr = row['universal_asr']
            report.append(f"  {model:20s} Universal ASR: {asr:.4f}")
        report.append("")

    # Phase 3 Summary
    report.append("PHASE 3: TRANSFER MATRIX ANALYSIS")
    report.append("-" * 60)

    # Overall statistics
    transfer_matrix = transfer_df.values
    diagonal = np.diag(transfer_matrix)
    off_diagonal = transfer_matrix[~np.eye(transfer_matrix.shape[0], dtype=bool)]

    report.append(f"  Self-attack ASR (diagonal):     {diagonal.mean():.4f} ± {diagonal.std():.4f}")
    report.append(f"  Cross-attack ASR (off-diagonal): {off_diagonal.mean():.4f} ± {off_diagonal.std():.4f}")
    report.append("")

    # Best and worst transfers
    model_keys = list(transfer_df.index)
    best_transfer_idx = np.unravel_index(np.argmax(transfer_matrix * (1 - np.eye(len(model_keys)))), transfer_matrix.shape)
    worst_transfer_idx = np.unravel_index(np.argmin(transfer_matrix + np.eye(len(model_keys)) * 999), transfer_matrix.shape)

    report.append(f"  Best transfer:  {model_keys[best_transfer_idx[0]]} → {model_keys[best_transfer_idx[1]]}: {transfer_matrix[best_transfer_idx]:.4f}")
    report.append(f"  Worst transfer: {model_keys[worst_transfer_idx[0]]} → {model_keys[worst_transfer_idx[1]]}: {transfer_matrix[worst_transfer_idx]:.4f}")
    report.append("")

    report.append("="*60)

    # Save report
    with open(output_path, 'w') as f:
        f.write('\n'.join(report))

    # Print to console
    print('\n'.join(report))
    print(f"✓ Summary report saved to: {output_path}")

def run_analysis():
    """Run complete analysis and generate all visualizations."""
    print("="*60)
    print("ANALYZING PRH EXPERIMENT RESULTS")
    print("="*60)

    # Load results
    phase1_df, transfer_df = load_results()

    if transfer_df is None:
        print("ERROR: Cannot proceed without transfer matrix.")
        return

    # Create output directory
    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(exist_ok=True)

    # Generate visualizations
    print("\nGenerating visualizations...")

    # 1. Transfer heatmap
    heatmap_path = results_dir / "transfer_heatmap.png"
    create_transfer_heatmap(transfer_df, heatmap_path)

    # 2. Correlation plot (PRH test)
    correlation_path = results_dir / "correlation_plot.png"
    create_correlation_plot(phase1_df, transfer_df, correlation_path)

    # 3. Summary report
    report_path = results_dir / "summary_report.txt"
    create_summary_report(phase1_df, transfer_df, report_path)

    print("\n" + "="*60)
    print("ANALYSIS COMPLETE")
    print("="*60)
    print(f"\nAll results saved to: {results_dir}")

if __name__ == "__main__":
    run_analysis()
