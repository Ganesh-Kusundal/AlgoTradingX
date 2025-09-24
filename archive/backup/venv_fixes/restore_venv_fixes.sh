#!/bin/bash
# DhanHQ Import Fixes Restore Script
# Created: September 23, 2025
# Purpose: Restore import fixes to virtual environment after recreating venv or package updates

set -e  # Exit on any error

echo "🔧 DhanHQ Import Fixes Restore Script"
echo "======================================"
echo

# Check if we're in the right directory
if [ ! -f "BROKER_FUNCTIONALITY_REPORT.md" ]; then
    echo "❌ Error: Please run this script from the AlgoTrading project root"
    echo "   Expected to find: BROKER_FUNCTIONALITY_REPORT.md"
    exit 1
fi

# Check if venv exists
if [ ! -d ".venv/lib/python3.9/site-packages/Dhan_Tradehull" ]; then
    echo "❌ Error: Virtual environment or Dhan_Tradehull package not found!"
    echo "   Expected path: .venv/lib/python3.9/site-packages/Dhan_Tradehull"
    echo
    echo "💡 Solutions:"
    echo "   1. Activate virtual environment: source .venv/bin/activate"
    echo "   2. Install packages: pip install Dhan_Tradehull dhanhq"
    exit 1
fi

# Check if backup exists
if [ ! -f "backup/venv_fixes/Dhan_Tradehull/Dhan_Tradehull.py" ]; then
    echo "❌ Error: Backup file not found!"
    echo "   Expected: backup/venv_fixes/Dhan_Tradehull/Dhan_Tradehull.py"
    exit 1
fi

echo "✅ Pre-flight checks passed"
echo

# Backup original file (just in case)
echo "💾 Creating backup of current file..."
cp .venv/lib/python3.9/site-packages/Dhan_Tradehull/Dhan_Tradehull.py \
   .venv/lib/python3.9/site-packages/Dhan_Tradehull/Dhan_Tradehull.py.backup.$(date +%Y%m%d_%H%M%S)

# Restore fixed version
echo "🔄 Restoring fixed version..."
cp backup/venv_fixes/Dhan_Tradehull/Dhan_Tradehull.py \
   .venv/lib/python3.9/site-packages/Dhan_Tradehull/

echo "✅ Import fixes restored successfully!"
echo

# Test the fix
echo "🧪 Testing broker import..."
if python -c "
import os
os.environ['DHAN_CLIENT_ID'] = 'test'
os.environ['DHAN_API_TOKEN'] = 'test'
from broker import get_broker
print('✅ Broker import successful!')
" 2>/dev/null; then
    echo "🎉 SUCCESS: All import fixes are working correctly!"
else
    echo "⚠️  WARNING: Broker import test failed. Check error messages above."
fi

echo
echo "📋 What was fixed:"
echo "   ✅ DhanFeed → MarketFeed"
echo "   ✅ OrderSocket → OrderUpdate"
echo "   ✅ All 6 references updated in Dhan_Tradehull.py"
echo
echo "🔍 To verify manually:"
echo "   python -c \"from broker import get_broker; print('Import working!')\""
echo
echo "📖 Documentation: backup/venv_fixes/README_IMPORT_FIXES.md"


