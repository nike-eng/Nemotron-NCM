import os
import sys
import json
import requests
from concurrent.futures import ThreadPoolExecutor

API_KEY = os.environ.get("OPENROUTER_API_KEY")

if not API_KEY:
    print("❌ Error: Please set your OPENROUTER_API_KEY environment variable.")
    sys.exit(1)

def fetch_free_models():
    """Queries OpenRouter for all currently available free models."""
    print("🔍 Fetching live list of free models from OpenRouter...")
    response = requests.get(
        "https://openrouter.ai/api/v1/models",
        headers={"Authorization": f"Bearer {API_KEY}"}
    )
    if response.status_code != 200:
        print(f"❌ Failed to fetch model list: {response.text}")
        return []
    
    all_models = response.json().get("data", [])
    free_models = []
    for m in all_models:
        model_id = m.get("id", "")
        if model_id.endswith(":free"):
            free_models.append({
                "id": model_id,
                "name": m.get("name", ""),
                "context": m.get("context_length", 0)
            })
    print(f"✅ Found {len(free_models)} free models.")
    return free_models

def pick_best_models(free_models):
    """Selects the best free models for coding, architecture, and research."""
    # Sort by context length to prioritize larger, more capable models
    sorted_models = sorted(free_models, key=lambda x: x["context"], reverse=True)
    
    # Define keyword priorities for each role
    coder_keywords = ["coder", "code", "deepseek", "qwen"]
    architect_keywords = ["llama", "nemotron", "mistral", "trinity"]
    researcher_keywords = ["gemini", "google", "gemma", "mini"]

    def find_best(keywords):
        for m in sorted_models:
            name_lower = m["name"].lower()
            if any(k in name_lower for k in keywords):
                return m["id"]
        return sorted_models[0]["id"] if sorted_models else None

    coder = find_best(coder_keywords)
    architect = find_best(architect_keywords)
    researcher = find_best(researcher_keywords)
    
    print(f"🧠 Selected Coder Model: {coder}")
    print(f"🏛️ Selected Architect Model: {architect}")
    print(f"🔬 Selected Researcher Model: {researcher}")
    
    return coder, architect, researcher

def ask_ai(model, system_prompt, user_prompt):
    """Sends a prompt to a specific model via OpenRouter."""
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

    if response.status_code != 200:
        return f"❌ API Error: {response.text}"

    return response.json()["choices"][0]["message"]["content"]

def run_jury(filepath):
    try:
        with open(filepath, "r") as f:
            code_content = f.read()
    except FileNotFoundError:
        print(f"❌ File {filepath} not found.")
        return

    print(f"📄 Reading file: {filepath} ({len(code_content)} characters)\n")

    # Step 1: Fetch live free models and pick the best ones
    free_models = fetch_free_models()
    if not free_models:
        print("❌ No free models available right now. Try again later.")
        return
    coder_model, architect_model, researcher_model = pick_best_models(free_models)

    print("\n⚡ Phase 1: Launching Independent Blind Reviews...")

    claude_prompt = "You are the Lead Systems Architect. Review this code focusing on overall architecture, GDExtension integration logic, and high-level design flaws. Cite specific lines of code."
    deepseek_prompt = "You are a Rust Systems Engineer. Review this code focusing strictly on memory safety, zero-cost abstractions, idiomatic Rust, and performance bottlenecks. Cite specific lines of code."
    gemini_prompt = "You are a Cross-Platform Researcher. Review this code focusing on WebAssembly (wasm32) compatibility, cross-platform issues, and Godot 4 API best practices. Cite specific lines of code."

    with ThreadPoolExecutor() as executor:
        future_claude = executor.submit(ask_ai, architect_model, claude_prompt, code_content)
        future_deepseek = executor.submit(ask_ai, coder_model, deepseek_prompt, code_content)
        future_gemini = executor.submit(ask_ai, researcher_model, gemini_prompt, code_content)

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

    # Use the architect model as the judge for the final synthesis
    final_verdict = ask_ai(
        architect_model,
        "You are an adversarial code reviewer. Find flaws in the other reviews and output the final corrected code.",
        adversarial_debate_prompt
    )

    print("\n" + "="*60)
    print("🏆 FINAL JURY VERDICT")
    print("="*60 + "\n")
    print(final_verdict)

if __name__ == "__main__":
    run_jury("Titan32BPhysicsCore/src/main.rs")
