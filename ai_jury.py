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
            # We limit the tokens to 1500 so OpenRouter doesn't reject the request
            "max_tokens": 1500, 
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
    # ==========================================
    print("⚡ Phase 1: Launching Independent Blind Reviews...")
    
    claude_prompt = "You are the Lead Systems Architect. Review this code focusing on overall architecture, GDExtension integration logic, and high-level design flaws. Cite specific lines of code."
    deepseek_prompt = "You are a Rust Systems Engineer. Review this code focusing strictly on memory safety, zero-cost abstractions, idiomatic Rust, and performance bottlenecks. Cite specific lines of code."
    gemini_prompt = "You are a Cross-Platform Researcher. Review this code focusing on WebAssembly (wasm32) compatibility, cross-platform issues, and Godot 4 API best practices. Cite specific lines of code."

    with ThreadPoolExecutor() as executor:
        future_claude = executor.submit(ask_ai, "~anthropic/claude-sonnet-latest", claude_prompt, code_content)
        future_deepseek = executor.submit(ask_ai, "deepseek/deepseek-v4-pro", deepseek_prompt, code_content)
        future_gemini = executor.submit(ask_ai, "~google/gemini-pro-latest", gemini_prompt, code_content)

        claude_review = future_claude.result()
        deepseek_review = future_deepseek.result()
        gemini_review = future_gemini.result()

    # PRINT THE INDIVIDUAL REVIEWS SO YOU CAN SEE THEM IN THE LOGS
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

    # ==========================================
    # PHASE 2: ADVERSARIAL DEBATE & SYNTHESIS
    # ==========================================
    print("\n⚔️ Phase 2: Adversarial Debate. Claude is cross-examining DeepSeek and Gemini...")
    
    adversarial_debate_prompt = f"""
    You are the Adversarial Judge. You have the original code and three independent reviews from DeepSeek, Gemini, and yourself (Claude).
    
    YOUR MISSION: Truth over helpfulness. Do not agree just to be polite. If an agent made a mistake, you must expose it.
    
    1. CROSS-EXAMINE: Identify specific errors, hallucinations, or bad advice in DeepSeek's and Gemini's reviews.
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
