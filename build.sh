#!/usr/bin/env bash
set -euo pipefail
python -c 'import sys; assert sys.version_info[:2] == (3,14), "Gunakan Python 3.14"'
work=$(mktemp -d)
trap 'rm -f "$work/source.tar.gz"; rmdir "$work"' EXIT
curl --fail --location --retry 3 --max-time 300 https://codeload.github.com/NousResearch/hermes-agent/tar.gz/refs/tags/v1.1.2 -o "$work/source.tar.gz"
echo "286541abb2def8b508cc7b0e795efe30412b5e907cb4fb608f2a2d6c79ec908e  $work/source.tar.gz" | sha256sum -c -
mkdir -p .nous
tar -xzf "$work/source.tar.gz" -C .nous --strip-components=1
python -m pip install -r requirements.txt -e ./.nous
python -m pip check
python -c 'from run_agent import AIAgent; print("Hermes Agent tersedia")'
