#!/usr/bin/env python3
"""
Session Initializer - SessionStart Hook Logic
Handles session initialization: resets logs, creates session state, and injects context.
Receives project_root from the controller for consistency.
"""

import json
import os
import sys
import logging

# Add parent directory to path to import path_utils
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from path_utils import get_paths

PROJECT_ROOT = None
LOGS_DIR = None
SESSION_FILE = None
SPECS_DIR = None
AGENTS_DIR = None
CONTEXT_BUILDER_LOG_FILE = None
DOC_UPDATER_LOG_FILE = None


def initialize_paths(project_root):
    """Initialize all path constants based on project root."""
    global PROJECT_ROOT, LOGS_DIR, SESSION_FILE, SPECS_DIR, AGENTS_DIR
    global CONTEXT_BUILDER_LOG_FILE, DOC_UPDATER_LOG_FILE
    
    paths = get_paths()
    PROJECT_ROOT = paths.project_root
    LOGS_DIR = os.path.join(paths.claude_dir, "logs")
    SESSION_FILE = os.path.join(LOGS_DIR, "session_state.json")
    
    # Specs directory is now 'specs' in the project root
    SPECS_DIR = os.path.join(PROJECT_ROOT, "specs")
    
    AGENTS_DIR = os.path.join(paths.claude_dir, "agents")
    
    # Define all log files that need to be reset
    CONTEXT_BUILDER_LOG_FILE = os.path.join(LOGS_DIR, "context_builder_debug.log")
    DOC_UPDATER_LOG_FILE = os.path.join(LOGS_DIR, "doc_updater_debug.log")


def reset_log_files():
    """Reset all session log files."""
    for log_file in [CONTEXT_BUILDER_LOG_FILE, DOC_UPDATER_LOG_FILE]:
        try:
            os.remove(log_file)
        except FileNotFoundError:
            pass  # It's okay if the file didn't exist


def create_session_state(session_id):
    """Create initial session state file."""
    os.makedirs(LOGS_DIR, exist_ok=True)
    
    initial_state = {
        "session_id": session_id,
        "current_prompt": "",
        "previous_prompt": "",
        "files_changed": [],
        "files_changed_in_session": []
    }
    
    with open(SESSION_FILE, 'w') as f:
        json.dump(initial_state, f, indent=2)


def build_agents_context():
    """Build context from available agents."""
    agents_parts = []
    
    # Check if agents directory exists and has .md files
    if not os.path.exists(AGENTS_DIR):
        return ""  # No agents directory, return empty string
    
    agent_files = []
    try:
        for item in os.listdir(AGENTS_DIR):
            if item.endswith('.md') and os.path.isfile(os.path.join(AGENTS_DIR, item)):
                agent_files.append(item)
    except Exception:
        return ""  # Error reading directory, return empty string
    
    if not agent_files:
        return ""  # No agent files found, return empty string
    
    # Only add header if we have agents
    agents_parts.append("\n=== AVAILABLE AGENTS ===")
    agents_parts.append("The following specialized agents are available for delegation:")
    
    for item in agent_files:
        path = os.path.join(AGENTS_DIR, item)
        try:
            with open(path, 'r') as f:
                content = f.read()
                # Extract key metadata from the frontmatter
                agent_name = item.replace('.md', '')
                
                # Parse frontmatter for description and tools
                description = "No description available"
                tools = "No tools specified"
                
                if content.startswith('---'):
                    frontmatter_end = content.find('---', 3)
                    if frontmatter_end != -1:
                        frontmatter = content[3:frontmatter_end]
                        for line in frontmatter.split('\n'):
                            if line.startswith('description:'):
                                description = line.split('description:', 1)[1].strip()
                            elif line.startswith('tools:'):
                                tools = line.split('tools:', 1)[1].strip()
                
                agents_parts.append(f"\n**{agent_name}**")
                agents_parts.append(f"Description: {description}")
                
        except Exception as e:
            agents_parts.append(f"\n--- Error reading {item}: {e} ---")
    
    agents_parts.append("\n=== END AGENTS ===")
    return "\n".join(agents_parts)


def build_context(session_id):
    """Build context from specs files."""
    context_parts = []
    context_parts.append("=== PROJECT CONTEXT ===")
    context_parts.append("This is meant to prime your context window. Do not attempt to implement anything at this stage. Say 'Context Injected' and then respond to the user prompt.")
    context_parts.append(f"The session_id for this session is: {session_id}")
    context_parts.append(f"Project root: {PROJECT_ROOT}")
    context_parts.append(f"Specs directory: {SPECS_DIR}")
    
    # Dynamically discover all .md files in specs/ (top-level only)
    if os.path.exists(SPECS_DIR):
        try:
            # Get all .md files and sort them alphabetically
            md_files = [item for item in os.listdir(SPECS_DIR) 
                       if item.endswith('.md') and os.path.isfile(os.path.join(SPECS_DIR, item))]
            md_files.sort()
            
            for item in md_files:
                    path = os.path.join(SPECS_DIR, item)
                    try:
                        with open(path, 'r') as f:
                            context_parts.append(f"\n--- {item} ---")
                            context_parts.append(f.read())
                    except Exception as e:
                        context_parts.append(f"\n--- Error reading {item}: {e} ---")
        except Exception as e:
            context_parts.append(f"\n--- Error accessing specs directory: {e} ---")
    else:
        context_parts.append(f"\n--- Specs directory not found at {SPECS_DIR} ---")
    
    # Add agents context if available
    agents_context = build_agents_context()
    if agents_context:
        context_parts.append(agents_context)
    
    context_parts.append("\n=== END CONTEXT ===")
    return "\n".join(context_parts)


def main():
    try:
        # Load input from stdin
        input_data = json.load(sys.stdin)
        
        # Get project_root from controller
        project_root = input_data.get("project_root")
        if not project_root:
            print(json.dumps({
                "error": "project_root not provided by controller"
            }))
            sys.exit(1)
        
        # Initialize all paths based on project_root
        initialize_paths(project_root)
        
        # Get other required fields
        session_id = input_data.get("session_id", "")
        source = input_data.get("source", "")
        
        if not session_id:
            sys.exit(0)
        
        # Reset log files
        reset_log_files()
        
        # Set up logging after reset to ensure fresh log
        os.makedirs(LOGS_DIR, exist_ok=True)
        logging.basicConfig(
            filename=CONTEXT_BUILDER_LOG_FILE,
            level=logging.DEBUG,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        
        logging.info(f"--- New Session Started: {session_id} ---")
        logging.info(f"Project root: {project_root}")
        logging.info(f"Session source: {source}")
        logging.info(f"Specs directory: {SPECS_DIR}")
        
        # Create initial session state
        create_session_state(session_id)
        logging.info("Created initial session state file")
        
        # Build and inject context
        context = build_context(session_id)
        logging.info("Built project context for injection")
        
        # Output JSON with context for Claude
        output = {
            "hookSpecificOutput": {
                "hookEventName": "SessionStart",
                "additionalContext": context
            }
        }
        
        print(json.dumps(output))
        logging.info("Context injection complete")
        
        sys.exit(0)
        
    except Exception as e:
        # Try to log the error
        try:
            if CONTEXT_BUILDER_LOG_FILE:
                logging.critical(f"An unhandled exception occurred in session initializer: {e}", exc_info=True)
        except:
            pass
        
        # Still exit cleanly
        sys.exit(0)


if __name__ == "__main__":
    main()