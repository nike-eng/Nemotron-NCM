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

# --- AI JURY LOGIC (Same as before) ---
def fetch_free_models():
    response = requests.get("https://openrouter.ai/api/v1/models", headers={"Authorization": f"Bearer {API_KEY}"})
    if response.status_code != 200: return []
    return [{"id": m["id"], "name": m.get("name", ""), "context": m.get("context_length", 0)} 
            for m in response.json().get("data", []) if m.get("id", "").endswith(":free")]

def pick_best_models(free_models):
    sorted_models = sorted(free_models, key=lambda x: x["context"], reverse=True)
    return (
        next((m["id"] for m in sorted_models if any(k in m["name"].lower() for k in ["coder", "code", "deepseek", "qwen"])), sorted_models[0]["id"]),
        next((m["id"] for m in sorted_models if any(k in m["name"].lower() for k in ["llama", "nemotron", "mistral"])), sorted_models[0]["id"]),
        next((m["id"] for m in sorted_models if any(k in m["name"].lower() for k in ["gemini", "google", "gemma"])), sorted_models[0]["id"])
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
    """Runs cargo test in the specified directory. Returns True if it passes."""
    print(f"🧪 Running tests in {directory}...")
    try:
        # Run cargo test. We capture output to keep the logs clean.
        result = subprocess.run(["cargo", "test"], cwd=directory, capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Tests PASSED.")
            return True
        else:
            print("❌ Tests FAILED.")
            print(result.stderr[-500:]) # Print the last 500 chars of the error
            return False
    except Exception as e:
        print(f"❌ Compilation crashed: {e}")
        return False

def run_battle(filepath):
    project_dir = os.path.dirname(filepath)
    filename = os.path.basename(filepath)
    
    # 1. Baseline Test
    print("\n⚔️ ROUND 1: Testing the Original Code...")
    original_passes = test_code(project_dir)
    
    # 2. AI Generation
    print("\n⚔️ ROUND 2: Summoning the AI Jury to fix the code...")
    with open(filepath, "r") as f: code_content = f.read()
    
    free_models = fetch_free_models()
    coder, architect, researcher = pick_best_models(free_models)
    
    review_prompt = "Review this Rust code and output the fully corrected version in a single markdown block."
    ai_response = ask_ai(architect, review_prompt, code_content)
    
    if not ai_response:
        print("❌ AI failed to respond. Aborting.")
        return

    # Extract code
    match = re.search(r"```(?:rust|rs)?\n(.*?)```", ai_response, re.DOTALL)
    if not match:
        print("⚠️ AI didn't output a code block. Aborting.")
        return
    
    ai_code = match.group(1).strip()
    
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
    
    if ai_passes and not original_passes:
        print("🎉 The AI successfully fixed the broken code! Keeping the changes.")
        # Keep AI code (already moved into place)
        os.remove(filepath + ".bak")
    elif ai_passes and original_passes:
        print("⚖️ Both versions passed. The AI optimized the code. Keeping the AI version.")
        os.remove(filepath + ".bak")
    else:
        print("🛑 The AI broke the code (or failed to fix it). Reverting to the original safe version.")
        shutil.move(filepath + ".bak", filepath) # Restore original

if __name__ == "__main__":
    run_battle("Titan32BPhysicsCore/src/main.rs")
