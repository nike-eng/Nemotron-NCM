import os
import sys
import json
import requests
import re
import shutil
import subprocess

# --- API Keys & URLs ---
GH_TOKEN = os.environ.get("GH_MODELS_TOKEN")
ANTHROPIC_API_KEY = "proxy-key" 

if not GH_TOKEN:
    print("❌ Error: Please set GH_MODELS_TOKEN.")
    sys.exit(1)

# --- CORRECTED ENDPOINTS ---
ANTHROPIC_URL = "http://localhost:8788/v1/messages" 
GITHUB_MODELS_URL = "https://models.inference.ai.azure.com/chat/completions"
MEMORY_FILE = "jury_memory.json"

# --- Memory Management ---
def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    return {"history": []}

def save_memory(memory, new_entry):
    memory["history"].append(new_entry)
    memory["history"] = memory["history"][-5:] 
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=2)

# --- API Calls ---
def ask_github_model(model_id, system_prompt, user_prompt):
    headers = {
        "Authorization": f"Bearer {GH_TOKEN}",
        "Content-Type": "application/json"
    }
    data = {
        "model": model_id,
        "max_tokens": 4096,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
    }
    response = requests.post(GITHUB_MODELS_URL, headers=headers, json=data)
    
    if response.status_code == 200:
        try:
            return response.json()["choices"][0]["message"]["content"]
        except requests.exceptions.JSONDecodeError:
            print(f"⚠️ Failed to decode JSON from {model_id}. Raw response: {response.text}")
            return None
    else:
        print(f"⚠️ GitHub Models Error ({model_id}): Status {response.status_code} - {response.text}")
        return None

def ask_claude(system_prompt, user_prompt):
    headers = {
        "x-api-key": ANTHROPIC_API_KEY,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json"
    }
    data = {
        "model": "claude-opus-4-7", 
        "max_tokens": 4096,
        "system": system_prompt,
        "messages": [{"role": "user", "content": user_prompt}]
    }
    response = requests.post(ANTHROPIC_URL, headers=headers, json=data)
    
    if response.status_code == 200:
        return response.json()["content"][0]["text"]
    
    print(f"⚠️ Proxy Error: {response.text}")
    return None

# --- Helpers ---
def extract_code_block(text):
    if not text: return None
    pattern = r"`{3}(?:rust|rs)?\n(.*?)`{3}"
    match = re.search(pattern, text, re.DOTALL)
    return match.group(1).strip() if match else None

def test_code(directory):
    print(f"🧪 Running tests in {directory}...")
    result = subprocess.run(["cargo", "test"], cwd=directory, capture_output=True, text=True)
    if result.returncode == 0:
        print("✅ Tests PASSED.")
        return True
    print("❌ Tests FAILED.")
    print(result.stderr[-500:])
    return False

# --- Main Execution ---
def run_battle(filepath):
    project_dir = os.path.dirname(filepath)
    memory = load_memory()
    memory_context = f"Past history: {json.dumps(memory['history'])}" if memory['history'] else "No history yet."
    
    print("\n⚔️ ROUND 1: Testing Original Code...")
    test_code(project_dir)
    
    with open(filepath, "r") as f: code_content = f.read()
    
    print("\n⚔️ ROUND 2: Convening the AI Jury...")
    
    print("  -> DeepSeek-R1 reviewing Rust Performance...")
    rust_review = ask_github_model(
        "deepseek/DeepSeek-R1",
        "You are a Rust Performance Engineer.",
        f"{memory_context}\n\nReview this Rust code for memory safety and performance:\n\n{code_content}"
    )
    
    print("  -> Llama 4 reviewing Architecture...")
    arch_review = ask_github_model(
        "meta/Llama-4-Maverick-17B-128E-Instruct",
        "You are a Lead Systems Architect.",
        f"{memory_context}\n\nReview this Rust code for architectural flaws:\n\n{code_content}"
    )

    if not rust_review or not arch_review:
        print("❌ Reviewer failed. Check your tokens or rate limits.")
        return

    print("  -> Claude (via NVIDIA Proxy) judging and writing final code...")
    backticks = "`" * 3
    judge_prompt = (
        "You are the Adversarial Judge. Synthesize these reviews and output the FINAL corrected code.\n\n"
        f"CRITICAL: Output the complete code inside a markdown block like this:\n{backticks}rust\n// code here\n{backticks}\n\n"
        f"--- ORIGINAL CODE ---\n{code_content}\n\n"
        f"--- DEEPSEEK'S REVIEW ---\n{rust_review}\n\n"
        f"--- LLAMA'S REVIEW ---\n{arch_review}"
    )
    
    ai_response = ask_claude(
        "You are an adversarial programmer. Output ONLY valid code in markdown.", 
        judge_prompt
    )
    
    if not ai_response:
        print("❌ Judge failed to respond.")
        return

    ai_code = extract_code_block(ai_response)
    if not ai_code:
        print("❌ Judge failed to output valid code.")
        return
        
    temp_filepath = filepath + ".ai_temp"
    with open(temp_filepath, "w") as f: f.write(ai_code)
    shutil.copy(filepath, filepath + ".bak")
    shutil.move(temp_filepath, filepath)
    
    print("\n⚔️ ROUND 3: Testing AI's Code...")
    ai_passes = test_code(project_dir)
    
    print("\n" + "="*50)
    print("🏆 FINAL DECISION")
    print("="*50)
    if ai_passes:
        print("🎉 AI passed! Keeping changes.")
        os.remove(filepath + ".bak")
        save_memory(memory, {"action": "accepted", "judge": "Claude (via NVIDIA)"})
    else:
        print("🛑 AI broke the code. Reverting.")
        shutil.move(filepath + ".bak", filepath)
        save_memory(memory, {"action": "rejected", "reason": "Tests failed"})

if __name__ == "__main__":
    run_battle("Titan32BPhysicsCore/src/main.rs")
