#!/usr/bin/env bash
# Generate verified ragdoll tasks. Usage: bash run_v5.sh          (5-task test)
#                                         bash run_v5.sh 0 60     (full run, resumable)
cd "$(dirname "$0")" || exit 1
read -r -s -p "Paste your NVIDIA key, then press Enter (it stays hidden): " NVIDIA_API_KEY
echo
if [[ ! "$NVIDIA_API_KEY" =~ ^nvapi-[A-Za-z0-9_-]+$ ]]; then
  echo "That is not a key (it starts with nvapi- and has no spaces). Run the script again."
  exit 1
fi
export NVIDIA_API_KEY NCM_V5=1 OUT=ncm_verified_v5.jsonl
export ONLY=ragdoll_pd_torque,ragdoll_step_joint,ragdoll_steps_to_settle,ragdoll_center_of_mass,ragdoll_is_balanced
python3 ncm_proposer.py "${1:-0}" "${2:-1}"
