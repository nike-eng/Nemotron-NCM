#!/usr/bin/env bash
# Generate verified ragdoll tasks. Usage: bash run_v5.sh          (5-task test)
#                                         bash run_v5.sh 0 60     (full run, resumable)
cd "$(dirname "$0")" || exit 1
for try in 1 2 3; do
  read -r -s -p "Paste your NVIDIA key, then press Enter (it stays hidden): " NVIDIA_API_KEY
  echo
  # drop spaces, line ends and quotes that phone copy/paste often adds
  NVIDIA_API_KEY="${NVIDIA_API_KEY//[[:space:]]/}"
  NVIDIA_API_KEY="${NVIDIA_API_KEY//[\"\']/}"
  [[ "$NVIDIA_API_KEY" =~ ^nvapi-[A-Za-z0-9_-]+$ ]] && break
  if [[ "$NVIDIA_API_KEY" == nvapi-* ]]; then start=yes; else start=no; fi
  echo "Not a key yet. Received ${#NVIDIA_API_KEY} characters; starts with nvapi-: $start."
  echo "Copy the key again (only the key), then paste it below."
  [[ $try == 3 ]] && exit 1
done
export NVIDIA_API_KEY NCM_V5=1 OUT=ncm_verified_v5.jsonl
export ONLY=ragdoll_pd_torque,ragdoll_step_joint,ragdoll_steps_to_settle,ragdoll_center_of_mass,ragdoll_is_balanced
python3 ncm_proposer.py "${1:-0}" "${2:-1}"
