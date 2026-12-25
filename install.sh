#!/usr/bin/env bash
set -euo pipefail

python3 -m pip install -e .

SKILLS_TARGET="${HOME}/.gemini/config/skills"
mkdir -p "${SKILLS_TARGET}"

for dir in ./skills/*/; do
  name="$(basename "${dir}")"
  rm -rf "${SKILLS_TARGET:?}/${name}"
  cp -R "${dir}" "${SKILLS_TARGET}/${name}"
  echo "Installed skill: ${name} -> ${SKILLS_TARGET}/${name}"
done

echo ""
echo "Done! Set your profile with:"
echo "  agentconsumer profile --currency IDR --wage 150000 --budget 3000000 --cooling-off 500000"
