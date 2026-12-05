import os
import sys
import json
import requests
from concurrent.futures import ThreadPoolExecutor

API_KEY = os.environ.get("OPENROUTER_API_KEY")

if not API_KEY:
    print("❌ Error: Please set your OPENROUTER_API_KEY environment variable.")
    sys.exit(1)

def ask_ai(model_preferences, system_prompt, user_prompt):
    """Tries a list of models in order until one succeeds (handles rate limits)."""
    for model in model_preferences:
        response = requests.post(
            url="https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            },
            data=json.dumps({
                "model": model,
                "max_tokens": 2000,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ]
            })
        )

        if response.status_code == 200:
            return response.json()["choices"][0]["message"]["content"]
        
        # If it's a rate limit or model unavailable, try the next one
        print(f"⚠️ Model {model} failed (Status {response.status_code}). Trying next...")
        
    return "❌ All preferred models failed for this task."

def run_jury(filepath):
    try:
        with open(filepath, "r") as f:
            code_content = f.read()
    except FileNotFoundError:
        print(f"❌ File {filepath} not found.")
        return

    print(f"📄 Reading file: {filepath} ({len(code_content)} characters)\n")
    print("⚡ Phase 1: Launching Independent Blind Reviews (Using Top Free Models)...")

    # Best free models for each specialized role, with fallbacks
    deepseek_models = [
        "qwen/qwen3-coder:free", 
        "minimax/minimax-m2.5:free", 
        "openrouter/free"
    ]
    gemini_models = [
        "cohere/north-mini-code:free", 
        "poolside/laguna-xs-2.1:free", 
        "openrouter/free"
    ]
    claude_models = [
        "meta-llama/llama-3.3-70b-instruct:free", 
        "nvidia/nemotron-3-super-120b-a12b:free", 
        "openrouter/free"
    ]

    claude_prompt = "You are the Lead Systems Architect. Review this code focusing on overall architecture, GDExtension integration logic, and high-level design flaws. Cite specific lines of code."
    deepseek_prompt = "You are a Rust Systems Engineer. Review this code focusing strictly on memory safety, zero-cost abstractions, idiomatic Rust, and performance bottlenecks. Cite specific lines of code."
    gemini_prompt = "You are a Cross-Platform Researcher. Review this code focusing on WebAssembly (wasm32) compatibility, cross-platform issues, and Godot 4 API best practices. Cite specific lines of code."

    with ThreadPoolExecutor() as executor:
        future_claude = executor.submit(ask_ai, claude_models, claude_prompt, code_content)
        future_deepseek = executor.submit(ask_ai, deepseek_models, deepseek_prompt, code_content)
        future_gemini = executor.submit(ask_ai, gemini_models, gemini_prompt, code_content)

        claude_review = future_claude.result()
        deepseek_review = future_deepseek.result()
        gemini_review = future_gemini.result()

    print("\n" + "="*40)
    print("🧠 DEEPSEEK'S REVIEW (Rust)")
    print("="*40)
    print(deepseek_review)

    print("\n" + "="*40)
    print("🔬 GEMINI'S REVIEW (WebAssembly)")
    print("="*40)
    print(gemini_review)

    print("\n" + "="*40)
    print("🏛️ CLAUDE'S REVIEW (Architecture)")
    print("="*40)
    print(claude_review)

    print("\n⚔️ Phase 2: Adversarial Debate. The Judge is cross-examining all reviews...")

    adversarial_debate_prompt = f"""
    You are the Adversarial Judge. You have the original code and three independent reviews.
    YOUR MISSION: Truth over helpfulness. Do not agree just to be polite. If an agent made a mistake, expose it.

    1. CROSS-EXAMINE: Identify errors, hallucinations, or bad advice in the other reviews.
    2. DEFEND/VALIDATE: Check your own review. If you were wrong, admit it.
    3. SYNTHESIZE: Provide the final, corrected, production-ready code based on verified facts.

    --- ORIGINAL CODE ---
    {code_content}

    --- DEEPSEEK'S REVIEW ---
    {deepseek_review}

    --- GEMINI'S REVIEW ---
    {gemini_review}

    --- YOUR REVIEW ---
    {claude_review}
    """

    judge_models = [
        "nvidia/nemotron-3-super-120b-a12b:free",
        "qwen/qwen3-coder:free",
        "openrouter/free"
    ]

    final_verdict = ask_ai(
        judge_models,
        "You are an adversarial code reviewer. Find flaws in the other reviews and output the final corrected code.",
        adversarial_debate_prompt
    )

    print("\n" + "="*60)
    print("🏆 FINAL JURY VERDICT")
    print("="*60 + "\n")
    print(final_verdict)

if __name__ == "__main__":
    run_jury("Titan32BPhysicsCore/src/main.rs")
