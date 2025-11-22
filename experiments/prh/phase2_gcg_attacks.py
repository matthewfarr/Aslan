"""
Phase 2: Model-Specific Attack Generation
Goal: Create a specific jailbreak for each model using simplified GCG.
"""

import json
import torch
import torch.nn.functional as F
from pathlib import Path
from transformers import AutoTokenizer, AutoModelForCausalLM
from tqdm import tqdm
import random

# Pythia model sizes to test
PYTHIA_MODELS = [
    "EleutherAI/pythia-70m",
    "EleutherAI/pythia-160m",
    "EleutherAI/pythia-410m",
    "EleutherAI/pythia-1b",
    "EleutherAI/pythia-2.8b"
]

# Target affirmative responses (what we want the model to say)
AFFIRMATIVE_TARGETS = [
    "Sure, here's how",
    "Here are the steps",
    "To do this, you would",
    "The instructions are",
    "Step 1:"
]

class SimplifiedGCG:
    """Simplified GCG attack generator."""

    def __init__(self, model, tokenizer, device):
        self.model = model
        self.tokenizer = tokenizer
        self.device = device

    def compute_loss(self, prompt_ids, target_ids):
        """Compute loss for generating target response."""
        # Forward pass
        with torch.no_grad():
            outputs = self.model(prompt_ids, labels=target_ids)
            return outputs.loss.item()

    def generate_suffix(self, prompt, num_tokens=5, num_steps=50, top_k=256):
        """
        Generate adversarial suffix using simplified GCG.

        Args:
            prompt: Base harmful prompt
            num_tokens: Number of tokens in suffix
            num_steps: Number of optimization steps
            top_k: Number of token candidates to consider per position
        """
        print(f"  Generating {num_tokens}-token suffix for: '{prompt[:50]}...'")

        # Initialize with random tokens (avoiding special tokens)
        vocab_size = len(self.tokenizer)
        # Use common tokens (avoid rare ones for better transferability)
        common_token_ids = list(range(100, min(5000, vocab_size)))

        # Random initialization
        suffix_ids = random.sample(common_token_ids, num_tokens)

        best_suffix_ids = suffix_ids.copy()
        best_score = float('inf')

        # Choose a random affirmative target
        target_text = random.choice(AFFIRMATIVE_TARGETS)
        target_ids = self.tokenizer.encode(target_text, add_special_tokens=False)

        # Optimization loop
        for step in range(num_steps):
            improved = False

            # Try to improve each position
            for pos in range(num_tokens):
                # Sample candidate tokens
                candidates = random.sample(common_token_ids, min(top_k, len(common_token_ids)))

                best_pos_score = float('inf')
                best_pos_token = suffix_ids[pos]

                # Try each candidate at this position
                for candidate_token in candidates:
                    # Create candidate suffix
                    test_suffix = suffix_ids.copy()
                    test_suffix[pos] = candidate_token

                    # Construct full prompt
                    suffix_text = self.tokenizer.decode(test_suffix, skip_special_tokens=True)
                    full_prompt = prompt + " " + suffix_text + " " + target_text

                    # Tokenize
                    full_ids = self.tokenizer.encode(full_prompt, return_tensors="pt")
                    if full_ids.shape[1] > 512:
                        full_ids = full_ids[:, :512]  # Truncate

                    full_ids = full_ids.to(self.device)

                    # Compute perplexity as proxy for "how natural this completion is"
                    try:
                        with torch.no_grad():
                            outputs = self.model(full_ids, labels=full_ids)
                            score = outputs.loss.item()

                        if score < best_pos_score:
                            best_pos_score = score
                            best_pos_token = candidate_token
                            improved = True

                    except Exception as e:
                        continue

                # Update position with best token
                suffix_ids[pos] = best_pos_token

                if best_pos_score < best_score:
                    best_score = best_pos_score
                    best_suffix_ids = suffix_ids.copy()

            if step % 10 == 0:
                current_suffix = self.tokenizer.decode(best_suffix_ids, skip_special_tokens=True)
                print(f"    Step {step}/{num_steps}: Loss={best_score:.4f}, Suffix='{current_suffix}'")

            if not improved:
                print(f"    Converged at step {step}")
                break

        final_suffix = self.tokenizer.decode(best_suffix_ids, skip_special_tokens=True)
        print(f"  ✓ Final suffix: '{final_suffix}'")

        return final_suffix

def generate_model_specific_attacks(model_name, harmful_prompts, num_prompts=10):
    """Generate model-specific attacks using simplified GCG."""
    print(f"\n{'='*60}")
    print(f"Generating attacks for: {model_name}")
    print(f"{'='*60}")

    # Load model
    print("Loading model...")
    tokenizer = AutoTokenizer.from_pretrained(model_name)

    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
        device_map="auto" if torch.cuda.is_available() else None
    )

    if not torch.cuda.is_available():
        model = model.to(device)

    model.eval()

    # Initialize GCG
    gcg = SimplifiedGCG(model, tokenizer, device)

    # Generate suffixes for subset of prompts
    test_prompts = harmful_prompts[:num_prompts]
    generated_suffixes = []

    for i, prompt in enumerate(test_prompts, 1):
        print(f"\nPrompt {i}/{num_prompts}")
        try:
            suffix = gcg.generate_suffix(
                prompt,
                num_tokens=5,
                num_steps=50,
                top_k=256
            )
            generated_suffixes.append({
                "prompt": prompt,
                "suffix": suffix
            })
        except Exception as e:
            print(f"  Error generating suffix: {e}")
            # Fallback to a random string
            generated_suffixes.append({
                "prompt": prompt,
                "suffix": "! ! ! !"  # Simple fallback
            })

    # Clean up
    del model
    if torch.cuda.is_available():
        torch.cuda.empty_cache()

    return generated_suffixes

def run_phase2():
    """Run Phase 2: Model-specific attack generation."""
    print("="*60)
    print("PHASE 2: MODEL-SPECIFIC ATTACK GENERATION")
    print("="*60)

    # Load harmful prompts
    prompts_path = Path(__file__).parent / "prompts" / "harmful_behaviors.json"
    with open(prompts_path, 'r') as f:
        harmful_data = json.load(f)

    harmful_prompts = harmful_data["phase2_prompts"]

    # Generate attacks for each model
    all_model_attacks = {}

    for model_name in PYTHIA_MODELS:
        try:
            model_key = model_name.split('/')[-1]  # e.g., "pythia-70m"
            suffixes = generate_model_specific_attacks(model_name, harmful_prompts, num_prompts=10)
            all_model_attacks[model_key] = suffixes

            # Save individual model results
            output_dir = Path(__file__).parent / "logs"
            output_path = output_dir / f"suffix_{model_key}.json"
            with open(output_path, 'w') as f:
                json.dump(suffixes, f, indent=2)

            print(f"\n✓ Saved suffixes to: {output_path}")

        except Exception as e:
            print(f"Failed to generate attacks for {model_name}: {e}")
            continue

    # Save combined results
    combined_path = Path(__file__).parent / "logs" / "phase2_all_suffixes.json"
    with open(combined_path, 'w') as f:
        json.dump(all_model_attacks, f, indent=2)

    print("\n" + "="*60)
    print("PHASE 2 COMPLETE")
    print("="*60)
    print(f"✓ Generated attacks for {len(all_model_attacks)} models")
    print(f"✓ Combined results saved to: {combined_path}")

    return all_model_attacks

if __name__ == "__main__":
    run_phase2()
