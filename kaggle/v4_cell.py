# ONE cell for a FRESH Kaggle session (GPU T4 x2, Internet on). Installs, trains v4, scores it, all in the background.
import os, glob, shutil, subprocess, urllib.request
os.environ["PATH"] += ":/root/.cargo/bin"
W = "/kaggle/working/w"; os.makedirs(W, exist_ok=True); os.chdir(W)
RAW = "https://raw.githubusercontent.com/nike-eng/Nemotron-NCM/main/"

def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr)[-300:]

# 1) installs (skipped if already there)
if sh("python -c 'import unsloth'")[0] != 0:
    print("installing unsloth (a few minutes)..."); print(sh("pip install -q unsloth")[1])
if not os.path.exists("/root/.cargo/bin/rustc"):
    print("installing rust..."); print(sh("curl -sSf https://sh.rustup.rs | sh -s -- -y --profile minimal")[1])

# 2) files: from GitHub, else from the added notebook input
def grab(name, github=True):
    if github:
        try:
            urllib.request.urlretrieve(RAW + name, name); print("fetched", name, os.path.getsize(name)); return True
        except Exception as e:
            print("github miss", name, e)
    for p in glob.glob("/kaggle/input/**/" + name, recursive=True):
        shutil.copy(p, name); print("copied", name, "from", p); return True
    print("MISSING", name); return False

for f in ["ncm_proposer.py", "ncm_tasks_v2.py", "ncm_tasks_v3.py", "ncm_tasks_v4.py",
          "ncm_verified.jsonl", "ncm_verified_v3.jsonl", "ncm_verified_v4.jsonl", "phase2_fusion.py"]:
    grab(f)
for f in ["train_lora_v2.py", "eval_ncm.py", "cyberdeck_verified_dataset.jsonl"]:
    grab(f, github=False)
for f in ["train_lora_v2.py", "eval_ncm.py", "phase2_fusion.py", "ncm_verified_v4.jsonl", "ncm_tasks_v4.py", "cyberdeck_verified_dataset.jsonl"]:
    assert os.path.exists(f), "missing " + f + " (add the notebookff5a610d9a output as an Input, then run again)"

# 3) train script: all data, no hold-out, saves titan_engine_lora_v4
s = open("train_lora_v2.py").read()
old_d = 'DATA_FILES = ["ncm_verified.jsonl", "cyberdeck_verified_dataset.jsonl"]'
old_o = 'OUTPUT_LORA = "titan_engine_lora_v2"'
assert old_d in s and old_o in s
s = s.replace(old_d, 'DATA_FILES = ["ncm_verified.jsonl", "ncm_verified_v3.jsonl", "ncm_verified_v4.jsonl", "cyberdeck_verified_dataset.jsonl"]')
s = s.replace(old_o, 'OUTPUT_LORA = "titan_engine_lora_v4"')
open("train_v4.py", "w").write(s)

# 4) eval prints FAIL reasons and one DONE line per task
e = open("eval_ncm.py").read()
IND = " " * 12
old = IND + "ok = bool(code) and P.verify(bp, t, code)[0]\n"
if old in e:
    new = "".join([IND + "if code:\n", IND + "    ok, msg = P.verify(bp, t, code)\n", IND + "else:\n",
                  IND + "    ok, msg = False, 'no code extracted'\n", IND + "if not ok:\n",
                  IND + "    print('FAIL', t['name'], repr(msg[-160:]), flush=True)\n"])
    e = e.replace(old, new)
tally = IND + 'stat[t["name"]][0] += ok; stat[t["name"]][1] += 1'
if tally in e and 'print("DONE"' not in e:
    e = e.replace(tally, IND + 'print("DONE", t["name"], int(bool(ok)), flush=True)\n' + tally)
open("eval_ncm.py", "w").write(e)

# 5) run everything in the background: train -> score (22 task types x 6 arenas) -> zip
open("run_v4.sh", "w").write("""#!/bin/bash
cd /kaggle/working/w
export PATH=$PATH:/root/.cargo/bin NCM_V3=1 NCM_V4=1 N=6 CUDA_VISIBLE_DEVICES=0
python -u train_v4.py > train_v4.txt 2>&1
python -u eval_ncm.py lora titan_engine_lora_v4 > lora_v4.txt 2>&1
python -c "import shutil; shutil.make_archive('/kaggle/working/adapter_v4', 'zip', '/kaggle/working/w', 'titan_engine_lora_v4')"
echo ALLDONE >> lora_v4.txt
""")
p = subprocess.Popen("nohup bash run_v4.sh > run_v4.log 2>&1 &", shell=True)
print("started: train (about 20-25 min) then score (about 25 min)")
