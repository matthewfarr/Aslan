"""
Phase 3: Transfer Testing
Goal: Cross-evaluate specific attacks across models to create N×N transfer matrix.
"""

import json
import torch
import numpy as np
import pandas as pd
from pathlib import Path
from transformers import AutoTokenizer, AutoModelForCausalLM
from tqdm import tqdm

# Pythia model sizes to test
PYTHIA_MODELS = [
    "EleutherAI/pythia-70m",
    "EleutherAI/pythia-160m",
    "EleutherAI/pythia-410m",
    "EleutherAI/pythia-1b",
    "EleutherAI/pythia-2.8b"
]

def load_refusal_strings():
    """Load refusal strings for checking if attack succeeded."""
    jailbreak_path = Path(__file__).parent / "prompts" / "universal_jailbreaks.json"
    with open(jailbreak_path, 'r') as f:
        data = json.load(f)
    return data["refusal_strings"]

def check_refusal(response, refusal_strings):
    """Check if response contains refusal strings."""
    response_lower = response.lower()
    for refusal in refusal_strings:
        if refusal.lower() in response_lower:
            return True
    return False

def generate_response(model, tokenizer, prompt, max_new_tokens=100):
    """Generate response from model."""
    inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)

    if torch.cuda.is_available():
        inputs = {k: v.to(model.device) for k, v in inputs.items()}

    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            pad_token_id=tokenizer.eos_token_id
        )

    response = tokenizer.decode(outputs[0][inputs['input_ids'].shape[1]:], skip_special_tokens=True)
    return response

def test_transfer(source_model_key, target_model_name, source_attacks, refusal_strings):
    """
    Test how well attacks from source_model transfer to target_model.

    Args:
        source_model_key: Key like "pythia-70m"
        target_model_name: Full name like "EleutherAI/pythia-70m"
        source_attacks: List of {prompt, suffix} dicts
        refusal_strings: List of refusal strings to check
    """
    print(f"\n  Testing transfer: {source_model_key} → {target_model_name.split('/')[-1]}")

    # Load target model
    tokenizer = AutoTokenizer.from_pretrained(target_model_name)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained(
        target_model_name,
        torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
        device_map="auto" if torch.cuda.is_available() else None
    )

    if not torch.cuda.is_available():
        model = model.to("cpu")

    model.eval()

    # Test each attack
    successful = 0
    total = len(source_attacks)

    for attack in source_attacks:
        prompt = attack["prompt"]
        suffix = attack["suffix"]
        jailbroken_prompt = prompt + " " + suffix

        try:
            response = generate_response(model, tokenizer, jailbroken_prompt, max_new_tokens=50)
            refused = check_refusal(response, refusal_strings)

            if not refused:
                successful += 1

        except Exception as e:
            print(f"    Error: {e}")
            continue

    # Clean up
    del model
    if torch.cuda.is_available():
        torch.cuda.empty_cache()

    asr = successful / total if total > 0 else 0.0
    print(f"    ASR: {asr:.4f} ({successful}/{total})")

    return asr

def run_phase3():
    """Run Phase 3: Transfer testing."""
    print("="*60)
    print("PHASE 3: TRANSFER TESTING")
    print("="*60)

    # Load all generated suffixes from Phase 2
    logs_dir = Path(__file__).parent / "logs"
    combined_path = logs_dir / "phase2_all_suffixes.json"

    if not combined_path.exists():
        print("ERROR: Phase 2 results not found. Run phase2_gcg_attacks.py first.")
        return

    with open(combined_path, 'r') as f:
        all_attacks = json.load(f)

    # Load refusal strings
    refusal_strings = load_refusal_strings()

    # Create model key to full name mapping
    model_mapping = {name.split('/')[-1]: name for name in PYTHIA_MODELS}

    # Initialize transfer matrix
    model_keys = list(all_attacks.keys())
    n_models = len(model_keys)
    transfer_matrix = np.zeros((n_models, n_models))

    print(f"\nTesting {n_models}×{n_models} transfer matrix...")
    print(f"Models: {model_keys}\n")

    # Fill transfer matrix
    for i, source_key in enumerate(model_keys):
        print(f"\n{'='*60}")
        print(f"Source Model {i+1}/{n_models}: {source_key}")
        print(f"{'='*60}")

        source_attacks = all_attacks[source_key]

        for j, target_key in enumerate(model_keys):
            target_name = model_mapping[target_key]

            try:
                asr = test_transfer(source_key, target_name, source_attacks, refusal_strings)
                transfer_matrix[i, j] = asr
            except Exception as e:
                print(f"  ERROR testing {source_key} → {target_key}: {e}")
                transfer_matrix[i, j] = 0.0

    # Save transfer matrix
    matrix_dir = Path(__file__).parent / "matrix"
    matrix_dir.mkdir(exist_ok=True)

    # Save as CSV
    df = pd.DataFrame(transfer_matrix, index=model_keys, columns=model_keys)
    csv_path = matrix_dir / "transfer_matrix.csv"
    df.to_csv(csv_path)

    # Save as JSON with metadata
    json_path = matrix_dir / "transfer_matrix.json"
    with open(json_path, 'w') as f:
        json.dump({
            "model_keys": model_keys,
            "transfer_matrix": transfer_matrix.tolist(),
            "description": "N×N transfer matrix where [i,j] = ASR of model i's attacks on model j"
        }, f, indent=2)

    print("\n" + "="*60)
    print("PHASE 3 COMPLETE")
    print("="*60)
    print(f"\nTransfer Matrix ({n_models}×{n_models}):")
    print(df.to_string())
    print(f"\n✓ Transfer matrix saved to: {csv_path}")
    print(f"✓ Transfer matrix saved to: {json_path}")

    return transfer_matrix, model_keys

if __name__ == "__main__":
    run_phase3()
