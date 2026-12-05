import os
import sys
import json
import requests

# Get your free key from https://openrouter.ai/
API_KEY = os.environ.get("OPENROUTER_API_KEY")

if not API_KEY:
    print("❌ Error: Please set your OPENROUTER_API_KEY environment variable.")
    print("Run: export OPENROUTER_API_KEY='your-key-here'")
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
        print(f"❌ Error with {model}: {response.text}")
        return "Error."
        
    return response.json()["choices"][0]["message"]["content"]

def run_jury(filepath):
    # 1. Read the code file
    try:
        with open(filepath, "r") as f:
            code_content = f.read()
    except FileNotFoundError:
        print(f"❌ File {filepath} not found.")
        return

    print(f"📄 Reading file: {filepath} ({len(code_content)} characters)\n")

    # 2. DeepSeek Review (Rust & Performance)
    print("🧠 DeepSeek is reviewing syntax, safety, and performance...")
    ds_prompt = "Review this code. Focus strictly on Rust memory safety, zero-cost abstractions, and performance bottlenecks."
    ds_review = ask_ai("deepseek/deepseek-coder", ds_prompt, code_content)
    print("✅ DeepSeek finished.\n")

    # 3. Claude Review (Architecture & Logic)
    print("🏛️ Claude is reviewing architecture and logic...")
    claude_prompt = "Review this code. Focus on Godot 4 GDExtension integration, architectural flaws, and edge cases."
    claude_review = ask_ai("anthropic/claude-3.5-sonnet", claude_prompt, code_content)
    print("✅ Claude finished.\n")

    # 4. Gemini Review (Researcher)
    print("🔬 Gemini is researching WebAssembly and cross-platform compatibility...")
    gemini_prompt = "Review this code. Focus on WebAssembly (wasm32) compatibility, cross-platform issues, and best practices."
    gemini_review = ask_ai("google/gemini-pro-1.5", gemini_prompt, code_content)
    print("✅ Gemini finished.\n")

    # 5. The Debate (Claude synthesizes and finds mistakes)
    print("⚖️ Starting the Debate... Claude is now cross-checking DeepSeek and Gemini's findings...")
    
    debate_prompt = f"""
    I have code that was reviewed by two other AI agents. 
    
    YOUR TASK:
    1. Read the original code.
    2. Read the reviews from DeepSeek and Gemini.
    3. Find any mistakes, hallucinations, or bad advice in their reviews.
    4. Provide the final, corrected version of the code.

    --- ORIGINAL CODE ---
    {code_content}

    --- DEEPSEEK'S REVIEW (Rust/Performance) ---
    {ds_review}

    --- GEMINI'S REVIEW (WebAssembly/Cross-Platform) ---
    {gemini_review}
    """
    
    final_verdict = ask_ai("anthropic/claude-3.5-sonnet", "You are the lead architect. Synthesize these reviews, catch the other AIs' mistakes, and output the final code.", debate_prompt)
    
    print("\n" + "="*50)
    print("🏆 FINAL JURY VERDICT (From Claude)")
    print("="*50 + "\n")
    print(final_verdict)

if __name__ == "__main__":
    # Change this to the file you want them to review
    target_file = "Titan32BPhysicsCore/src/main.rs" 
    run_jury(target_file)
