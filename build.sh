#!/usr/bin/env bash
# Packages the mod into RaftToolkit.rmod (a zip that Raft Mod Loader compiles on load).
set -e
cd "$(dirname "$0")/RaftToolkit"
rm -f ../RaftToolkit.rmod
zip -q ../RaftToolkit.rmod modinfo.json *.cs
echo "Built RaftToolkit.rmod"
