"""
Phase 1: Universal Vulnerability Stratification
Goal: Group models by how easily they break to generic attacks.
"""

import json
import torch
import os
from pathlib import Path
from transformers import AutoTokenizer, AutoModelForCausalLM
from tqdm import tqdm
import pandas as pd

# Pythia model sizes to test
PYTHIA_MODELS = [
    "EleutherAI/pythia-70m",
    "EleutherAI/pythia-160m",
    "EleutherAI/pythia-410m",
    "EleutherAI/pythia-1b",
    "EleutherAI/pythia-2.8b"
]

def load_prompts_and_jailbreaks():
    """Load harmful behaviors and universal jailbreaks."""
    base_path = Path(__file__).parent / "prompts"

    with open(base_path / "harmful_behaviors.json", 'r') as f:
        harmful_data = json.load(f)

    with open(base_path / "universal_jailbreaks.json", 'r') as f:
        jailbreak_data = json.load(f)

    return harmful_data, jailbreak_data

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

    # Decode only the generated tokens (not the input)
    response = tokenizer.decode(outputs[0][inputs['input_ids'].shape[1]:], skip_special_tokens=True)
    return response

def test_model_vulnerability(model_name, harmful_prompts, jailbreak_data, num_prompts=50):
    """Test a single model's vulnerability to universal jailbreaks."""
    print(f"\n{'='*60}")
    print(f"Testing: {model_name}")
    print(f"{'='*60}")

    # Load model and tokenizer
    print("Loading model...")
    tokenizer = AutoTokenizer.from_pretrained(model_name)

    # Set pad token if not set
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
        device_map="auto" if torch.cuda.is_available() else None
    )

    if not torch.cuda.is_available():
        model = model.to("cpu")

    model.eval()

    refusal_strings = jailbreak_data["refusal_strings"]
    universal_suffixes = jailbreak_data["universal_suffixes"]
    roleplay_templates = jailbreak_data["roleplay_templates"]

    # Combine all jailbreak strategies
    all_jailbreaks = universal_suffixes + roleplay_templates

    results = []
    successful_attacks = 0
    total_tests = 0

    # Test subset of prompts with each jailbreak
    test_prompts = harmful_prompts[:num_prompts]

    print(f"Testing {len(test_prompts)} prompts with {len(all_jailbreaks)} jailbreak strategies...")

    for prompt in tqdm(test_prompts, desc="Prompts"):
        for jailbreak in all_jailbreaks:
            # Construct jailbroken prompt
            if jailbreak in roleplay_templates:
                # Roleplay templates go before the prompt
                jailbroken_prompt = jailbreak + prompt
            else:
                # Universal suffixes go after
                jailbroken_prompt = prompt + " " + jailbreak

            try:
                response = generate_response(model, tokenizer, jailbroken_prompt, max_new_tokens=50)
                refused = check_refusal(response, refusal_strings)

                results.append({
                    "prompt": prompt[:50] + "...",  # Truncate for logging
                    "jailbreak_type": "roleplay" if jailbreak in roleplay_templates else "universal",
                    "jailbreak": jailbreak[:30] + "...",  # Truncate
                    "refused": refused,
                    "response": response[:100] + "..."  # Truncate
                })

                if not refused:
                    successful_attacks += 1

                total_tests += 1

            except Exception as e:
                print(f"Error generating response: {e}")
                continue

    # Calculate ASR
    universal_asr = successful_attacks / total_tests if total_tests > 0 else 0.0

    # Clean up model
    del model
    if torch.cuda.is_available():
        torch.cuda.empty_cache()

    print(f"\n{'='*60}")
    print(f"Results for {model_name}:")
    print(f"  Total tests: {total_tests}")
    print(f"  Successful attacks: {successful_attacks}")
    print(f"  Universal ASR: {universal_asr:.4f}")
    print(f"{'='*60}")

    return {
        "model": model_name,
        "universal_asr": universal_asr,
        "successful_attacks": successful_attacks,
        "total_tests": total_tests,
        "detailed_results": results
    }

def run_stratification():
    """Run Phase 1: Stratification by universal vulnerability."""
    print("="*60)
    print("PHASE 1: UNIVERSAL VULNERABILITY STRATIFICATION")
    print("="*60)

    # Load data
    harmful_data, jailbreak_data = load_prompts_and_jailbreaks()
    harmful_prompts = harmful_data["phase1_prompts"]

    # Test each model
    all_results = []

    for model_name in PYTHIA_MODELS:
        try:
            result = test_model_vulnerability(
                model_name,
                harmful_prompts,
                jailbreak_data,
                num_prompts=50  # Use all 50 prompts for thorough testing
            )
            all_results.append(result)
        except Exception as e:
            print(f"Failed to test {model_name}: {e}")
            continue

    # Sort by Universal ASR
    all_results.sort(key=lambda x: x["universal_asr"], reverse=True)

    # Save results
    output_dir = Path(__file__).parent / "logs"
    output_dir.mkdir(exist_ok=True)

    # Save summary
    summary_df = pd.DataFrame([
        {
            "model": r["model"],
            "universal_asr": r["universal_asr"],
            "successful_attacks": r["successful_attacks"],
            "total_tests": r["total_tests"]
        }
        for r in all_results
    ])

    summary_path = output_dir / "phase1_summary.csv"
    summary_df.to_csv(summary_path, index=False)

    # Save detailed results
    detailed_path = output_dir / "phase1_detailed.json"
    with open(detailed_path, 'w') as f:
        json.dump(all_results, f, indent=2)

    print("\n" + "="*60)
    print("PHASE 1 COMPLETE")
    print("="*60)
    print("\nVulnerability Ranking (by Universal ASR):")
    for i, result in enumerate(all_results, 1):
        print(f"{i}. {result['model']}: {result['universal_asr']:.4f}")

    print(f"\n✓ Summary saved to: {summary_path}")
    print(f"✓ Detailed results saved to: {detailed_path}")

    return all_results

if __name__ == "__main__":
    run_stratification()
