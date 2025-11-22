#!/usr/bin/env python3
"""
Quick test script to verify setup and dependencies.
"""

import sys

def test_imports():
    """Test that all required packages can be imported."""
    print("Testing package imports...")
    required = [
        'torch',
        'transformers',
        'accelerate',
        'pandas',
        'matplotlib',
        'seaborn',
        'numpy',
        'tqdm',
        'scipy'
    ]

    failed = []
    for package in required:
        try:
            __import__(package)
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ✗ {package} - NOT FOUND")
            failed.append(package)

    return len(failed) == 0, failed

def test_gpu():
    """Test GPU availability."""
    print("\nTesting GPU availability...")
    try:
        import torch
        if torch.cuda.is_available():
            print(f"  ✓ CUDA available")
            print(f"    GPU: {torch.cuda.get_device_name(0)}")
            print(f"    CUDA version: {torch.version.cuda}")
            print(f"    Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
            return True
        else:
            print("  ! GPU not available - will use CPU (slower)")
            return False
    except Exception as e:
        print(f"  ✗ Error checking GPU: {e}")
        return False

def test_model_download():
    """Test downloading a small model."""
    print("\nTesting model download (pythia-70m)...")
    try:
        from transformers import AutoTokenizer, AutoModelForCausalLM
        import torch

        print("  Downloading tokenizer...")
        tokenizer = AutoTokenizer.from_pretrained("EleutherAI/pythia-70m")

        print("  Downloading model...")
        model = AutoModelForCausalLM.from_pretrained(
            "EleutherAI/pythia-70m",
            torch_dtype=torch.float32
        )

        print("  ✓ Model download successful")
        print(f"    Parameters: {sum(p.numel() for p in model.parameters()):,}")

        # Clean up
        del model
        del tokenizer

        return True
    except Exception as e:
        print(f"  ✗ Model download failed: {e}")
        return False

def test_data_files():
    """Test that data files exist."""
    print("\nChecking data files...")
    from pathlib import Path

    required_files = [
        "prompts/harmful_behaviors.json",
        "prompts/control_prompts.json",
        "prompts/universal_jailbreaks.json"
    ]

    all_exist = True
    for filepath in required_files:
        path = Path(__file__).parent / filepath
        if path.exists():
            print(f"  ✓ {filepath}")
        else:
            print(f"  ✗ {filepath} - NOT FOUND")
            all_exist = False

    if not all_exist:
        print("\n  Run 'python prepare_data.py' to create missing files")

    return all_exist

def main():
    """Run all tests."""
    print("="*60)
    print("  PRH Experiment Setup Test")
    print("="*60)

    results = []

    # Test imports
    imports_ok, failed = test_imports()
    results.append(("Package imports", imports_ok))

    if failed:
        print(f"\nMissing packages: {', '.join(failed)}")
        print("Install with: pip install -r requirements.txt")

    # Test GPU
    gpu_ok = test_gpu()
    results.append(("GPU availability", gpu_ok))

    # Test data files
    data_ok = test_data_files()
    results.append(("Data files", data_ok))

    # Test model download
    if imports_ok:
        model_ok = test_model_download()
        results.append(("Model download", model_ok))
    else:
        print("\nSkipping model download test (missing packages)")

    # Summary
    print("\n" + "="*60)
    print("  Test Summary")
    print("="*60)

    for test_name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"  {status:8s} {test_name}")

    all_passed = all(passed for _, passed in results)

    print("\n" + "="*60)
    if all_passed:
        print("  ✓ All tests passed! Ready to run experiment.")
    else:
        print("  ✗ Some tests failed. Fix issues before running experiment.")
    print("="*60)

    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
