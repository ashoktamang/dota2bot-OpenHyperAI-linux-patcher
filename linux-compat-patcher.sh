#!/bin/bash

# Open Hyper AI (OHA) - Linux Compatibility Patcher
# Combined shell script to fix case-sensitivity issues for OHA bots on Linux.

# Ensure we're running from the script's directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
WORKSHOP_DIR="$( dirname "$SCRIPT_DIR" )"

echo "OHA Linux Compatibility Patcher"
echo "Target: $WORKSHOP_DIR"
echo "--------------------------------"

# Use python3 to perform the complex renaming and regex replacement safely
python3 <<EOF
import os
import re
import sys

target_path = "$WORKSHOP_DIR"

def lowercase_filesystem(path):
    print("Step 1: Normalizing filenames...")
    for root, dirs, files in os.walk(path, topdown=False):
        for f in files:
            old = os.path.join(root, f)
            new = os.path.join(root, f.lower())
            if old != new: os.rename(old, new)
        for d in dirs:
            old = os.path.join(root, d)
            new = os.path.join(root, d.lower())
            if old != new: os.rename(old, new)

def patch_line(line):
    def lowercase_str(m):
        q, inner = m.group(1), m.group(2)
        if any(c in inner for c in './\\\\') or inner.lower() in ['bots', 'funlib', 'botlib', 'fretbots', 'customize', 'buff']:
            return f"{q}{inner.lower()}{q}"
        return m.group(0)
    keywords = ['require', 'dofile', 'LinkLuaModifier', '/BotLib/', '/FunLib/', '/Customize/', '/FretBots/']
    if any(k.lower() in line.lower() for k in keywords):
        return re.sub(r'([\'"])(.*?)([\'"])', lowercase_str, line)
    return line

def patch_lua(path):
    print("Step 2: Patching Lua import paths...")
    count = 0
    for root, dirs, files in os.walk(path):
        for f in files:
            if f.endswith(".lua"):
                file_path = os.path.join(root, f)
                with open(file_path, 'r', encoding='utf-8') as file:
                    lines = file.readlines()
                new_lines = [patch_line(l) for l in lines]
                if new_lines != lines:
                    with open(file_path, 'w', encoding='utf-8') as file:
                        file.writelines(new_lines)
                    count += 1
    print(f"Finished. Updated {count} files.")

lowercase_filesystem(target_path)
patch_lua(target_path)
EOF

echo "--------------------------------"
echo "[SUCCESS] OHA is now Linux-compatible!"
