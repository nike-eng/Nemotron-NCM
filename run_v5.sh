#!/usr/bin/env bash
# Generate verified ragdoll tasks. Usage: bash run_v5.sh          (5-task test)
#                                         bash run_v5.sh 0 60     (full run, resumable)
#        add "alt" first for the second model: bash run_v5.sh alt
cd "$(dirname "$0")" || exit 1
for try in 1 2 3; do
  echo "Paste your NVIDIA key and press Enter. You WILL see it; the screen is wiped right after."
  echo "Do not screenshot while the key is on screen."
  read -r -p "key> " pasted
  printf '\033[H\033[2J\033[3J'   # wipe screen and scrollback
  # pick the key out of whatever was pasted (quotes, "Bearer ...", "export X=..." and so on)
  if [[ "$pasted" =~ (nvapi-[A-Za-z0-9_-]{8,}) ]]; then
    NVIDIA_API_KEY="${BASH_REMATCH[1]}"
    echo "Got a key (${#NVIDIA_API_KEY} characters)."
    break
  fi
  echo "No key in that: received ${#pasted} characters, none of them an nvapi- key."
  echo "Copy the key on the NVIDIA page, then long-press here and tap Paste BEFORE pressing Enter."
  [[ $try == 3 ]] && exit 1
done
unset pasted
export NVIDIA_API_KEY NCM_V5=1 OUT=ncm_verified_v5.jsonl
export ONLY=ragdoll_pd_torque,ragdoll_step_joint,ragdoll_steps_to_settle,ragdoll_center_of_mass,ragdoll_is_balanced
# "bash run_v5.sh alt" uses a second teacher model (when the default one returns 404)
if [[ "$1" == alt ]]; then export NCM_MODEL=nvidia/nemotron-3.5-super-vl-120b-a12b; shift; fi
echo "Teacher model: ${NCM_MODEL:-nvidia/nemotron-3-ultra-550b-a55b}"
python3 ncm_proposer.py "${1:-0}" "${2:-1}"
