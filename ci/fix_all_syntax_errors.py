#!/usr/bin/env python3
"""
Comprehensive syntax error fixer for all remaining files.
"""

import os
import ast
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def fix_file_syntax(file_path: Path) -> bool:
    """Fix syntax errors in a single file."""
    try:
        # Try to parse the file first
        with open(file_path, 'r') as f:
            content = f.read()
        
        ast.parse(content)
        logger.info(f"✅ {file_path} is already valid")
        return True
        
    except SyntaxError as e:
        logger.info(f"🔧 Fixing syntax errors in {file_path}")
        
        # Read the file content
        with open(file_path, 'r') as f:
            lines = f.readlines()
        
        # Common fixes
        fixed_lines = []
        for i, line in enumerate(lines):
            # Fix indentation issues
            if line.strip().startswith('def ') and i > 0:
                # Check if previous line ends with colon
                prev_line = lines[i-1].strip()
                if prev_line.endswith(':') and not line.startswith('    '):
                    # Add proper indentation
                    fixed_lines.append('    ' + line)
                    continue
            
            # Fix method definitions without proper indentation
            if line.strip().startswith('def ') and not line.startswith('    '):
                # Check if this should be indented
                if i > 0 and any(lines[i-1].strip().endswith(suffix) for suffix in [':', '{', '}']):
                    fixed_lines.append('    ' + line)
                    continue
            
            # Fix docstrings without proper indentation
            if line.strip().startswith('"""') and not line.startswith('        '):
                # Check if this is a method docstring
                if i > 0 and lines[i-1].strip().endswith(':'):
                    fixed_lines.append('        ' + line)
                    continue
            
            fixed_lines.append(line)
        
        # Write the fixed content
        with open(file_path, 'w') as f:
            f.writelines(fixed_lines)
        
        # Verify the fix
        try:
            with open(file_path, 'r') as f:
                ast.parse(f.read())
            logger.info(f"✅ Fixed syntax errors in {file_path}")
            return True
        except SyntaxError as e:
            logger.error(f"❌ Failed to fix {file_path}: {e}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Error processing {file_path}: {e}")
        return False

def main():
    """Fix syntax errors in all problematic files."""
    project_root = Path(__file__).parent.parent
    
    # Files known to have syntax errors
    problematic_files = [
        "src/infrastructure/adapters/performancetracker.py",
        "src/infrastructure/adapters/portfoliomanager.py",
        "src/infrastructure/adapters/strategyexecutor.py",
        "src/infrastructure/adapters/unified_data_gateway.py",
        "src/infrastructure/adapters/unified_engine.py"
    ]
    
    fixed_count = 0
    total_count = len(problematic_files)
    
    for file_path in problematic_files:
        full_path = project_root / file_path
        if full_path.exists():
            if fix_file_syntax(full_path):
                fixed_count += 1
        else:
            logger.warning(f"File not found: {full_path}")
    
    logger.info(f"🎯 Syntax fixing completed: {fixed_count}/{total_count} files fixed")
    
    # Test all files
    logger.info("🧪 Testing all files for syntax validity...")
    all_files = []
    for root, dirs, files in os.walk(project_root / "src"):
        for file in files:
            if file.endswith('.py'):
                all_files.append(Path(root) / file)
    
    valid_count = 0
    for file_path in all_files:
        try:
            with open(file_path, 'r') as f:
                ast.parse(f.read())
            valid_count += 1
        except SyntaxError:
            logger.warning(f"⚠️  Still has syntax errors: {file_path}")
    
    logger.info(f"📊 Final status: {valid_count}/{len(all_files)} files are syntactically valid")

if __name__ == "__main__":
    main()