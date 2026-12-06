import os, requests
from kaggle_secrets import UserSecretsClient

def _get_secret(name: str) -> str:
    val = os.environ.get(name, "").strip()
    if val:
        return val
    try:
        return (UserSecretsClient().get_secret(name) or "").strip()
    except Exception:
        return ""

def _clean_code(msg: dict) -> str:
    raw = msg.get("content") or msg.get("reasoning") or ""
    if raw.strip():
        for fence in ["```gdscript", "```rust", "```cpp", "```lua", "```wgsl", "```"]:
            raw = raw.replace(fence, "")
        return raw.strip()
    return ""

def ask_free_cloud_coder(system_prompt: str, user_prompt: str, model: str = "openrouter/free") -> str:
    # 1. Primary: OpenRouter (3-attempt loop)
    or_key = _get_secret("OPENROUTER_API_KEY")
    if or_key:
        url = "https:" + chr(47)*2 + "openrouter.ai" + chr(47) + "api" + chr(47) + "v1" + chr(47) + "chat" + chr(47) + "completions"
        for _ in range(3):
            try:
                resp = requests.post(
                    url,
                    headers={
                        "Authorization": f"Bearer {or_key}",
                        "Content-Type": "application/json",
                        "HTTP-Referer": "https:" + chr(47)*2 + "github.com" + chr(47) + "nike-eng" + chr(47) + "Nemotron-NCM",
                        "X-Title": "TitanRAGE"
                    },
                    json={
                        "model": model,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt}
                        ],
                        "max_tokens": 1400,
                        "temperature": 0.1
                    },
                    timeout=45
                )
                resp.raise_for_status()
                cleaned = _clean_code(resp.json()["choices"][0]["message"])
                if cleaned:
                    return cleaned
            except Exception:
                continue

    # 2. Automatic Failover: NVIDIA NIM Free API (320B-552B models)
    nv_key = _get_secret("NVIDIA_API_KEY")
    if nv_key:
        nv_url = "https:" + chr(47)*2 + "integrate.api.nvidia.com" + chr(47) + "v1" + chr(47) + "chat" + chr(47) + "completions"
        nv_models = [
            "z-ai/glm-5.3-flash",
            "deepseek-ai/deepseek-v4.1-flash",
            "nvidia/nemotron-3-ultra-550b-a55b",
            "meta/llama-3.3-70b-instruct",
        ]
        for nv_model in nv_models:
            try:
                resp = requests.post(
                    nv_url,
                    headers={
                        "Authorization": f"Bearer {nv_key}",
                        "Content-Type": "application/json",
                        "Accept": "application/json",
                    },
                    json={
                        "model": nv_model,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt}
                        ],
                        "max_tokens": 1400,
                        "temperature": 0.1
                    },
                    timeout=60
                )
                resp.raise_for_status()
                cleaned = _clean_code(resp.json()["choices"][0]["message"])
                if cleaned:
                    print(f"[CloudBrain] Failover success via NVIDIA ({nv_model})")
                    return cleaned
            except Exception:
                continue

    return "extends Node3D\n"
