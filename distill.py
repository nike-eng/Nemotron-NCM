import os
import requests
import json
import subprocess
import re
import time
import shutil

NVIDIA_API_KEY = os.environ.get("NVIDIA_API_KEY")
if not NVIDIA_API_KEY:
    raise ValueError("Missing NVIDIA_API_KEY environment variable")
    
DATASET_FILE = "titanrage_distilled_dataset.jsonl"

def ask_nemotron(prompt, language="Rust"):
    headers = {
        "Authorization": f"Bearer {NVIDIA_API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "nvidia/nemotron-3-ultra-550b-a55b",
        "messages": [{"role": "user", "content": f"Write {language} code for this task. Output ONLY the code block: {prompt}"}],
        "max_tokens": 2048,
        "temperature": 0.2
    }
    response = requests.post("https://integrate.api.nvidia.com/v1/chat/completions", headers=headers, json=data)
    
    if response.status_code == 200:
        return response.json()["choices"][0]["message"]["content"]
    else:
        print(f"❌ API Error: {response.status_code} - {response.text}")
        return None

def extract_code(text):
    if not text: return None
    match = re.search(r"```[a-zA-Z]*\n(.*?)```", text, re.DOTALL)
    if match:
        return match.group(1).strip()
    if "```" in text:
        return None  # malformed or cut off, skip it
    return text.strip()

def test_code(code, ext=".rs"):
    """Tests code in an isolated sandbox so we don't break the main engine."""
    sandbox_dir = "temp_sandbox"
    if os.path.exists(sandbox_dir):
        shutil.rmtree(sandbox_dir)
    os.makedirs(sandbox_dir)

    if ext == ".rs":
        # Create a minimal Cargo project
        os.makedirs(f"{sandbox_dir}/src")
        with open(f"{sandbox_dir}/Cargo.toml", "w") as f:
            f.write('[package]\nname = "sandbox"\nversion = "0.1.0"\nedition = "2021"\n')
        with open(f"{sandbox_dir}/src/main.rs", "w") as f:
            f.write(code)
        
        print(f"🧪 Testing code in {sandbox_dir}...")
        result = subprocess.run(["cargo", "test"], cwd=sandbox_dir, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ PASSED! Saving to dataset...")
            return True
        else:
            print(f"❌ FAILED. Error log:")
            print(result.stderr[-500:])
            return False
    else:
        print(f"⚠️ Cannot test {ext} files via cargo. Saving raw.")
        return True

# --- THE PIPELINE ---
base_tasks = [
    {"prompt": "Write a Rust function `calculate_knockback` that applies a force vector to a Player struct.", "ext": ".rs"},
    {"prompt": "Write a Rust unit test for a collision function.", "ext": ".rs"},
    {"prompt": "Write a Rust function `apply_gravity` that updates a player's Y position based on a delta time.", "ext": ".rs"},
    {"prompt": "Write a Rust function that hashes the game state for rollback netcode.", "ext": ".rs"},
    {"prompt": "Write a Rust function to check if two AABB bounding boxes intersect.", "ext": ".rs"},
    {"prompt": "Write a GDScript function that calls a Rust extension to apply damage to a player.", "ext": ".gd"},
    {"prompt": "Write a GDScript function that rotates a 3D camera based on mouse movement.", "ext": ".gd"},
    {"prompt": "Write a GDScript `_physics_process` function for a character with jump and sprint.", "ext": ".gd"},
    {"prompt": "Write a GDScript signal that triggers when a player's health drops below zero.", "ext": ".gd"},
    {"prompt": "Write a WGSL fragment shader for a simple PBR material with a roughness value.", "ext": ".wgsl"},
    {"prompt": "Write a WGSL vertex shader that applies a model-view-projection matrix to a 3D vertex.", "ext": ".wgsl"},
    {"prompt": "Write a Python script to parse a JSONL file and count how many entries contain the word 'Rust'.", "ext": ".py"},
    {"prompt": "Write a Rust struct `Player` with health, position, and velocity fields, and an `update` method.", "ext": ".rs"},
    {"prompt": "Write a Rust function to calculate the dot product of two 3D vectors using tuples.", "ext": ".rs"},
    {"prompt": "Write a GDScript function to spawn an enemy at a random spawn point from a list.", "ext": ".gd"}
]
import random

combos = {
    "a Player":             ["apply damage to", "heal", "respawn", "apply knockback to", "calculate velocity for"],
    "an Enemy":             ["apply damage to", "spawn", "destroy", "apply knockback to", "calculate velocity for"],
    "a Projectile":         ["spawn", "destroy", "calculate velocity for", "rotate"],
    "a Loot Box":           ["spawn", "destroy", "rotate"],
    "a Cover Pillar":       ["spawn", "destroy", "scale", "translate"],
    "an Arena Spawn Point": ["translate", "rotate"],
    "a Weapon":             ["spawn", "destroy", "rotate", "scale"],
    "a Vehicle":            ["spawn", "destroy", "calculate velocity for", "apply knockback to", "rotate"],
}
lang_ext = {"Rust": ".rs", "GDScript": ".gd"}

generated = [
    {"prompt": f"Write a {lang} function to {action} {entity}.", "ext": ext}
    for entity, actions in combos.items()
    for action in actions
    for lang, ext in lang_ext.items()
]
random.shuffle(generated)

tasks = base_tasks + generated
tasks = tasks[:20]   # test with 20 first, then delete this line

print("🚀 Starting Distillation Pipeline...")
for task in tasks:
    print(f"\n=============================================")
    print(f"🧠 Asking Nemotron: {task['prompt']}")
    ai_response = ask_nemotron(task['prompt'], {".rs": "Rust", ".gd": "GDScript", ".wgsl": "WGSL", ".py": "Python"}[task['ext']])
    
    if ai_response:
        code = extract_code(ai_response)
        if code:
            if test_code(code, task['ext']):
                entry = {
                    "messages": [
                        {"role": "user", "content": task['prompt']},
                        {"role": "assistant", "content": code}
                    ]
                }
                with open(DATASET_FILE, "a") as f:
                    f.write(json.dumps(entry) + "\n")
    time.sleep(2)

