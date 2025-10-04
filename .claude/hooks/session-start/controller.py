#!/usr/bin/env python3
"""
Session Start Controller - Routes to session initialization scripts
Dynamically determines and passes project root to all child scripts
"""

import subprocess
import sys
import os
import json

# Add parent directory to path to import path_utils
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from path_utils import get_paths

def main():
    paths = get_paths()
    script_dir = paths.get_hook_dir('session-start')
    project_root = paths.project_root
    
    hook_input = sys.stdin.read()
    
    try:
        input_data = json.loads(hook_input)
        
        input_data['project_root'] = project_root
        
        enhanced_input = json.dumps(input_data)
        
        context_builder_path = os.path.join(script_dir, "context_builder.py")
        subprocess.run(
            [sys.executable, context_builder_path], 
            input=enhanced_input, 
            text=True, 
            check=True
        )
        
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON input: {e}")
        sys.exit(1)
    except subprocess.CalledProcessError as e:
        print(f"Error executing script: {e}")
        sys.exit(1)
    except FileNotFoundError as e:
        print(f"Script not found: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()