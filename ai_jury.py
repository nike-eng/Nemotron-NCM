import os
import sys
import json
import requests
from concurrent.futures import ThreadPoolExecutor

# Get your free key from https://openrouter.ai/
API_KEY = os.environ.get("OPENROUTER_API_KEY")

if not API_KEY:
    print("❌ Error: Please set your OPENROUTER_API_KEY environment variable.")
    sys.exit(1)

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

    # ==========================================
    # PHASE 1: SPECIALIZED BLIND REVIEWS
    # (Run in parallel so they don't influence each other)
    # ==========================================
    print("⚡ Phase 1: Launching Independent Blind Reviews (Parallel)...")
    
    claude_prompt = "You are the Lead Systems Architect. Review this code focusing on overall architecture, GDExtension integration logic, and high-level design flaws. Cite specific lines of code."
    deepseek_prompt = "You are a Rust Systems Engineer. Review this code focusing strictly on memory safety, zero-cost abstractions, idiomatic Rust, and performance bottlenecks. Cite specific lines of code."
    gemini_prompt = "You are a Cross-Platform Researcher. Review this code focusing on WebAssembly (wasm32) compatibility, cross-platform issues, and Godot 4 API best practices. Cite specific lines of code."

    # We use a ThreadPoolExecutor to query all three AIs at the exact same time
    with ThreadPoolExecutor() as executor:
        future_claude = executor.submit(ask_ai, "~anthropic/claude-sonnet-latest", claude_prompt, code_content)
        future_deepseek = executor.submit(ask_ai, "deepseek/deepseek-v4-pro", deepseek_prompt, code_content)
        future_gemini = executor.submit(ask_ai, "~google/gemini-pro-latest", gemini_prompt, code_content)

        claude_review = future_claude.result()
        deepseek_review = future_deepseek.result()
        gemini_review = future_gemini.result()

    print("✅ Phase 1 Complete: Blind reviews gathered.\n")

    # ==========================================
    # PHASE 2: ADVERSARIAL DEBATE & SYNTHESIS
    # (Claude cross-examines the others and catches lies)
    # ==========================================
    print("⚔️ Phase 2: Adversarial Debate. Claude is cross-examining DeepSeek and Gemini...")
    
    # The "Truth over Helpfulness" prompt stops the AI from being polite and agreeing with bad code
    adversarial_debate_prompt = f"""
    You are the Adversarial Judge. You have the original code and three independent reviews from DeepSeek, Gemini, and yourself (Claude).
    
    YOUR MISSION: Truth over helpfulness. Do not agree just to be polite. If an agent made a mistake, you must expose it.
    
    1. CROSS-EXAMINE: Identify specific errors, hallucinations, or bad advice in DeepSeek's and Gemini's reviews. If they lied or made a mistake, call it out explicitly.
    2. DEFEND/VALIDATE: Check your own review. If you were wrong, admit it and correct it.
    3. SYNTHESIZE: Provide the final, corrected, production-ready code based ONLY on verified facts.

    --- ORIGINAL CODE ---
    {code_content}

    --- DEEPSEEK'S REVIEW (Rust/Performance) ---
    {deepseek_review}

    --- GEMINI'S REVIEW (WebAssembly/Cross-Platform) ---
    {gemini_review}

    --- YOUR REVIEW (Architecture) ---
    {claude_review}
    """
    
    final_verdict = ask_ai(
        "~anthropic/claude-sonnet-latest", 
        "You are an adversarial code reviewer. Find the flaws in the other reviews and output the final corrected code.", 
        adversarial_debate_prompt
    )
    
    print("\n" + "="*60)
    print("🏆 FINAL JURY VERDICT (Adversarial Synthesis)")
    print("="*60 + "\n")
    print(final_verdict)

if __name__ == "__main__":
    # Change this to the file you want them to review
    target_file = "Titan32BPhysicsCore/src/main.rs" 
    run_jury(target_file)
