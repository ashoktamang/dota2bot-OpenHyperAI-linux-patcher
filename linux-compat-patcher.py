import os
import re
import sys

# Open Hyper AI (OHA) - Linux Compatibility Patcher
# This script normalizes file names to lowercase and patches Lua import paths
# to fix case-sensitivity issues on Linux.

def lowercase_filesystem(target_path):
    print(f"--- Step 1: Normalizing filenames in {target_path} ---")
    # Walk bottom-up to rename files before parents
    for root, dirs, files in os.walk(target_path, topdown=False):
        for f in files:
            old_path = os.path.join(root, f)
            new_path = os.path.join(root, f.lower())
            if old_path != new_path:
                os.rename(old_path, new_path)
        for d in dirs:
            old_path = os.path.join(root, d)
            new_path = os.path.join(root, d.lower())
            if old_path != new_path:
                os.rename(old_path, new_path)
    print("Filesystem normalized.")

def patch_line(line):
    # Match strings inside path-related functions
    def lowercase_str(match):
        quote = match.group(1)
        inner = match.group(2)
        # Check if it looks like a path or common module name
        if any(c in inner for c in './\\') or inner.lower() in ['bots', 'funlib', 'botlib', 'fretbots', 'customize', 'buff']:
            return f"{quote}{inner.lower()}{quote}"
        return match.group(0)

    # Trigger replacement for lines containing these keywords
    keywords = ['require', 'dofile', 'LinkLuaModifier', '/BotLib/', '/FunLib/', '/Customize/', '/FretBots/']
    if any(k.lower() in line.lower() for k in keywords):
        return re.sub(r'([\'"])(.*?)([\'"])', lowercase_str, line)
    return line

def patch_lua_code(target_path):
    print(f"--- Step 2: Patching Lua import paths in {target_path} ---")
    count = 0
    for root, dirs, files in os.walk(target_path):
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
    print(f"Finished. Patched {count} files.")

if __name__ == "__main__":
    # Assume target is the parent directory of this script's location
    script_dir = os.path.dirname(os.path.abspath(__file__))
    workshop_dir = os.path.dirname(script_dir)
    
    # Safety check: ensure we are in a workshop folder
    if "3246316298" not in workshop_dir:
        print(f"Error: Script seems to be in the wrong location: {workshop_dir}")
        print("Please place it inside the 'install-to-vscript' folder of the OHA mod.")
        sys.exit(1)

    lowercase_filesystem(workshop_dir)
    patch_lua_code(workshop_dir)
    print("\n[SUCCESS] OHA is now Linux-compatible!")
