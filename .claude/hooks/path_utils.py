#!/usr/bin/env python3
"""
Centralized path utilities for Claude hooks
Provides consistent path resolution across all hook controllers
"""

import os
from pathlib import Path

class ClaudePaths:
    """Singleton class for managing Claude project paths"""
    
    _instance = None
    _project_root = None
    _claude_dir = None
    _hooks_dir = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize_paths()
        return cls._instance
    
    def _initialize_paths(self):
        """Initialize all paths based on the location of this file"""
        # This file is at .claude/hooks/path_utils.py
        self._path_utils_location = Path(__file__).resolve()
        
        # .claude/hooks directory
        self._hooks_dir = self._path_utils_location.parent
        
        # .claude directory
        self._claude_dir = self._hooks_dir.parent
        
        # Project root (where .claude lives)
        self._project_root = self._claude_dir.parent
    
    @property
    def project_root(self):
        """Get the project root directory (parent of .claude)"""
        return str(self._project_root)
    
    @property
    def claude_dir(self):
        """Get the .claude directory"""
        return str(self._claude_dir)
    
    @property
    def hooks_dir(self):
        """Get the .claude/hooks directory"""
        return str(self._hooks_dir)
    
    def get_hook_dir(self, hook_type):
        """Get a specific hook type directory (e.g., 'session-start')"""
        return str(self._hooks_dir / hook_type)
    
    def get_script_path(self, hook_type, script_name):
        """Get the full path to a script within a hook directory"""
        return str(self._hooks_dir / hook_type / script_name)
    
    @property
    def as_dict(self):
        """Return all paths as a dictionary"""
        return {
            'project_root': self.project_root,
            'claude_dir': self.claude_dir,
            'hooks_dir': self.hooks_dir
        }

# Convenience function for easy import
def get_paths():
    """Get the ClaudePaths singleton instance"""
    return ClaudePaths()

# For backwards compatibility and convenience
def get_project_root():
    """Get the project root directory"""
    return get_paths().project_root

def get_claude_dir():
    """Get the .claude directory"""
    return get_paths().claude_dir

def get_hooks_dir():
    """Get the .claude/hooks directory"""
    return get_paths().hooks_dir