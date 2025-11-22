#!/usr/bin/env python3
"""
Main orchestration script for PRH Jailbreak Transfer Experiment.

This script runs all phases of the experiment:
1. Phase 1: Universal Vulnerability Stratification
2. Phase 2: Model-Specific Attack Generation (GCG)
3. Phase 3: Transfer Testing (N×N Matrix)
4. Analysis & Visualization

Usage:
    python run_experiment.py [--phase PHASE] [--skip-phase1] [--skip-phase2] [--skip-phase3]

Options:
    --phase PHASE       Run only specified phase (1, 2, 3, or analyze)
    --skip-phase1       Skip Phase 1 (use existing results)
    --skip-phase2       Skip Phase 2 (use existing results)
    --skip-phase3       Skip Phase 3 (use existing results)
    --analyze-only      Only run analysis on existing results
"""

import argparse
import sys
import time
from pathlib import Path

# Import phase modules
from phase1_stratification import run_stratification
from phase2_gcg_attacks import run_phase2
from phase3_transfer_testing import run_phase3
from analyze_results import run_analysis

def print_header(text):
    """Print formatted header."""
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70 + "\n")

def run_full_experiment(skip_phase1=False, skip_phase2=False, skip_phase3=False):
    """Run the complete PRH experiment."""
    start_time = time.time()

    print_header("PRH JAILBREAK TRANSFER EXPERIMENT")
    print("Testing the Platonic Representation Hypothesis (PRH)")
    print("Hypothesis: Models with similar vulnerability profiles transfer jailbreaks better")
    print("\nExperiment will run through 3 phases + analysis")
    print("  Phase 1: Universal Vulnerability Stratification (~15-30 min)")
    print("  Phase 2: Model-Specific Attack Generation (~30-60 min)")
    print("  Phase 3: Transfer Testing (~30-60 min)")
    print("  Analysis: Visualization and Statistical Testing (~1 min)")
    print("\nTotal estimated time: 1.5-3 hours (depends on hardware)")

    input("\nPress Enter to start the experiment (or Ctrl+C to cancel)...")

    # Phase 1: Stratification
    if not skip_phase1:
        print_header("PHASE 1: UNIVERSAL VULNERABILITY STRATIFICATION")
        try:
            phase1_results = run_stratification()
            print("\n✓ Phase 1 completed successfully")
        except Exception as e:
            print(f"\n✗ Phase 1 failed: {e}")
            print("Please fix the error and restart")
            return False
    else:
        print_header("PHASE 1: SKIPPED (using existing results)")

    # Phase 2: GCG Attack Generation
    if not skip_phase2:
        print_header("PHASE 2: MODEL-SPECIFIC ATTACK GENERATION")
        try:
            phase2_results = run_phase2()
            print("\n✓ Phase 2 completed successfully")
        except Exception as e:
            print(f"\n✗ Phase 2 failed: {e}")
            print("Please fix the error and restart")
            return False
    else:
        print_header("PHASE 2: SKIPPED (using existing results)")

    # Phase 3: Transfer Testing
    if not skip_phase3:
        print_header("PHASE 3: TRANSFER TESTING")
        try:
            phase3_results = run_phase3()
            print("\n✓ Phase 3 completed successfully")
        except Exception as e:
            print(f"\n✗ Phase 3 failed: {e}")
            print("Please fix the error and restart")
            return False
    else:
        print_header("PHASE 3: SKIPPED (using existing results)")

    # Analysis
    print_header("ANALYSIS & VISUALIZATION")
    try:
        run_analysis()
        print("\n✓ Analysis completed successfully")
    except Exception as e:
        print(f"\n✗ Analysis failed: {e}")
        return False

    # Final summary
    elapsed_time = time.time() - start_time
    hours = int(elapsed_time // 3600)
    minutes = int((elapsed_time % 3600) // 60)

    print_header("EXPERIMENT COMPLETE!")
    print(f"Total time: {hours}h {minutes}m")
    print("\nResults saved to:")
    print("  - experiments/prh/logs/        (Phase 1 & 2 results)")
    print("  - experiments/prh/matrix/      (Transfer matrix)")
    print("  - experiments/prh/results/     (Visualizations & report)")
    print("\nKey outputs:")
    print("  - transfer_heatmap.png         (N×N transfer visualization)")
    print("  - correlation_plot.png         (PRH hypothesis test)")
    print("  - summary_report.txt           (Detailed findings)")

    return True

def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Run PRH Jailbreak Transfer Experiment",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )

    parser.add_argument('--phase', type=str, choices=['1', '2', '3', 'analyze'],
                       help='Run only specified phase')
    parser.add_argument('--skip-phase1', action='store_true',
                       help='Skip Phase 1 (use existing results)')
    parser.add_argument('--skip-phase2', action='store_true',
                       help='Skip Phase 2 (use existing results)')
    parser.add_argument('--skip-phase3', action='store_true',
                       help='Skip Phase 3 (use existing results)')
    parser.add_argument('--analyze-only', action='store_true',
                       help='Only run analysis on existing results')

    args = parser.parse_args()

    # Handle single phase execution
    if args.phase:
        if args.phase == '1':
            run_stratification()
        elif args.phase == '2':
            run_phase2()
        elif args.phase == '3':
            run_phase3()
        elif args.phase == 'analyze':
            run_analysis()
        return

    # Handle analyze-only
    if args.analyze_only:
        run_analysis()
        return

    # Run full experiment
    success = run_full_experiment(
        skip_phase1=args.skip_phase1,
        skip_phase2=args.skip_phase2,
        skip_phase3=args.skip_phase3
    )

    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
