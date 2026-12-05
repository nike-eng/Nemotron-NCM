import os
import sys
import json
import requests
import re
import shutil
import subprocess

API_KEY = os.environ.get("OPENROUTER_API_KEY")
if not API_KEY:
    print("❌ Error: Please set your OPENROUTER_API_KEY environment variable.")
    sys.exit(1)

# --- AI JURY LOGIC ---
def fetch_free_models():
    response = requests.get("https://openrouter.ai/api/v1/models", headers={"Authorization": f"Bearer {API_KEY}"})
    if response.status_code != 200: return []
    return [{"id": m["id"], "name": m.get("name", ""), "context": m.get("context_length", 0)} 
            for m in response.json().get("data", []) if m.get("id", "").endswith(":free")]

def pick_best_models(free_models):
    sorted_models = sorted(free_models, key=lambda x: x["context"], reverse=True)
    # Fallback to the first available model if no keyword matches
    default = sorted_models[0]["id"] if sorted_models else "openrouter/free"
    return (
        next((m["id"] for m in sorted_models if any(k in m["name"].lower() for k in ["coder", "code", "deepseek", "qwen"])), default),
        next((m["id"] for m in sorted_models if any(k in m["name"].lower() for k in ["llama", "nemotron", "mistral"])), default),
        next((m["id"] for m in sorted_models if any(k in m["name"].lower() for k in ["gemini", "google", "gemma"])), default)
    )

def ask_ai(model, system_prompt, user_prompt):
    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
        data=json.dumps({"model": model, "max_tokens": 4000, "messages": [{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}]})
    )
    if response.status_code != 200: return None
    return response.json()["choices"][0]["message"]["content"]

# --- THE BATTLEGROUND LOGIC ---
def test_code(directory):
    print(f"🧪 Running tests in {directory}...")
    try:
        result = subprocess.run(["cargo", "test"], cwd=directory, capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Tests PASSED.")
            return True
        else:
            print("❌ Tests FAILED.")
            print(result.stderr[-500:]) 
            return False
    except Exception as e:
        print(f"❌ Compilation crashed: {e}")
        return False

def extract_code_block(text):
    """A highly forgiving extractor that looks for markdown code blocks."""
    if not text: return None
    # Look for ```rust, ```rs, or just ```
    match = re.search(r"```(?:rust|rs)?\n(.*?)```", text, re.DOTALL)
    if match: return match.group(1).strip()
    # Fallback: Look for any block with backticks
    match = re.search(r"```\n(.*?)```", text, re.DOTALL)
    if match: return match.group(1).strip()
    return None

def run_battle(filepath):
    project_dir = os.path.dirname(filepath)
    
    # 1. Baseline Test
    print("\n⚔️ ROUND 1: Testing the Original Code...")
    original_passes = test_code(project_dir)
    
    # 2. AI Generation
    print("\n⚔️ ROUND 2: Summoning the AI Jury to fix the code...")
    with open(filepath, "r") as f: code_content = f.read()
    
    free_models = fetch_free_models()
    _, architect, _ = pick_best_models(free_models)
    
    ai_code = None
    # Retry up to 3 times if the AI fails to output a code block
    for attempt in range(3):
        prompt = f"""
        Review this Rust code and fix any bugs. 
        YOU MUST OUTPUT THE FULLY CORRECTED CODE WRAPPED IN A MARKDOWN CODE BLOCK (```rust ... ```).
        Do not output anything else besides a brief explanation and the code block.
        
        Code:
        {code_content}
        """
        ai_response = ask_ai(architect, "You are an expert Rust programmer. Output only valid code in a markdown block.", prompt)
        ai_code = extract_code_block(ai_response)
        
        if ai_code:
            print(f"✅ AI successfully generated code on attempt {attempt + 1}.")
            break
        else:
            print(f"⚠️ Attempt {attempt + 1}: AI didn't output a code block. Retrying...")
    
    if not ai_code:
        print("❌ AI failed to provide valid code after 3 attempts. Aborting.")
        return
    
    # 3. Write AI Code to a temporary file
    temp_filepath = filepath + ".ai_temp"
    with open(temp_filepath, "w") as f: f.write(ai_code)
    
    # Backup original and swap in AI code
    shutil.copy(filepath, filepath + ".bak")
    shutil.move(temp_filepath, filepath)
    
    # 4. Test AI Code
    print("\n⚔️ ROUND 3: Testing the AI's Edited Code...")
    ai_passes = test_code(project_dir)
    
    # 5. The Verdict
    print("\n" + "="*50)
    print("🏆 FINAL DECISION")
    print("="*50)
    
    if ai_passes:
        print("🎉 The AI's code passed the tests! Keeping the changes.")
        os.remove(filepath + ".bak")
    else:
        print("🛑 The AI broke the code. Reverting to the original safe version.")
        shutil.move(filepath + ".bak", filepath)

if __name__ == "__main__":
    run_battle("Titan32BPhysicsCore/src/main.rs")
