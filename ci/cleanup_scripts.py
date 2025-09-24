#!/usr/bin/env python3
"""
Scripts Directory Cleanup
Removes 80+ duplicate/legacy scripts, keeping only essential ones
"""

import os
import shutil
import logging
from pathlib import Path
from typing import List

logger = logging.getLogger(__name__)


def cleanup_scripts_directory(project_root: Path):
    """Clean up scripts directory, keeping only essential scripts."""
    
    scripts_dir = project_root / "scripts"
    backup_dir = project_root / "backup_before_cleanup" / "scripts"
    backup_dir.mkdir(parents=True, exist_ok=True)
    
    # Essential scripts to keep
    essential_scripts = {
        "__init__.py",
        "README.md",
        "logging_config.py",
        "setup_env.sh",
        "quick_parity_check.sh",
        "cli.py",
        "main.py"
    }
    
    # Scripts to remove (80+ files)
    scripts_to_remove = []
    
    for script_file in scripts_dir.iterdir():
        if script_file.is_file() and script_file.name not in essential_scripts:
            scripts_to_remove.append(script_file.name)
    
    logger.info(f"🗑️ Removing {len(scripts_to_remove)} duplicate/legacy scripts...")
    
    removed_count = 0
    for script_name in scripts_to_remove:
        script_path = scripts_dir / script_name
        
        try:
            # Backup before removal
            backup_path = backup_dir / script_name
            shutil.copy2(script_path, backup_path)
            
            # Remove original
            script_path.unlink()
            removed_count += 1
            
            logger.info(f"  Removed: {script_name}")
            
        except Exception as e:
            logger.error(f"  Failed to remove {script_name}: {str(e)}")
    
    logger.info(f"✅ Removed {removed_count} scripts, kept {len(essential_scripts)} essential ones")
    
    return removed_count


def cleanup_demos_directory(project_root: Path):
    """Clean up demos directory, keeping only 1-2 essential demos."""
    
    demos_dir = project_root / "demos"
    backup_dir = project_root / "backup_before_cleanup" / "demos"
    backup_dir.mkdir(parents=True, exist_ok=True)
    
    # Essential demos to keep
    essential_demos = {
        "README.md",
        "demo_centralized_db.py"  # Keep one essential demo
    }
    
    # Demos to remove
    demos_to_remove = []
    
    for demo_file in demos_dir.iterdir():
        if demo_file.is_file() and demo_file.name not in essential_demos:
            demos_to_remove.append(demo_file.name)
    
    logger.info(f"🗑️ Removing {len(demos_to_remove)} demo files...")
    
    removed_count = 0
    for demo_name in demos_to_remove:
        demo_path = demos_dir / demo_name
        
        try:
            # Backup before removal
            backup_path = backup_dir / demo_name
            shutil.copy2(demo_path, backup_path)
            
            # Remove original
            demo_path.unlink()
            removed_count += 1
            
            logger.info(f"  Removed: {demo_name}")
            
        except Exception as e:
            logger.error(f"  Failed to remove {demo_name}: {str(e)}")
    
    logger.info(f"✅ Removed {removed_count} demo files, kept {len(essential_demos)} essential ones")
    
    return removed_count


def main():
    """Main entry point for scripts cleanup."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Clean up scripts and demos directories")
    parser.add_argument("--project-root", type=Path, default=Path.cwd(),
                       help="Project root directory")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    # Setup logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    logger.info("🧹 Starting scripts and demos cleanup...")
    
    # Clean up scripts directory
    scripts_removed = cleanup_scripts_directory(args.project_root)
    
    # Clean up demos directory
    demos_removed = cleanup_demos_directory(args.project_root)
    
    total_removed = scripts_removed + demos_removed
    
    print(f"✅ Cleanup completed successfully")
    print(f"📊 Scripts removed: {scripts_removed}")
    print(f"📊 Demos removed: {demos_removed}")
    print(f"📊 Total files removed: {total_removed}")
    print(f"💾 Files backed up to: {args.project_root}/backup_before_cleanup/")


if __name__ == "__main__":
    main()