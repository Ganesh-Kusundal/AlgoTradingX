#!/bin/bash
# Comprehensive CI Test Execution Script
# Runs all tests and generates comprehensive reports

set -euo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CI_DIR="$PROJECT_ROOT/ci"
REPORTS_DIR="$PROJECT_ROOT/reports"
LOG_FILE="$REPORTS_DIR/ci_run_$(date +%Y%m%d_%H%M%S).log"

# Create reports directory
mkdir -p "$REPORTS_DIR"

# Logging function
log() {
    echo -e "${BLUE}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1" | tee -a "$LOG_FILE"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1" | tee -a "$LOG_FILE"
}

success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1" | tee -a "$LOG_FILE"
}

warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1" | tee -a "$LOG_FILE"
}

# Check prerequisites
check_prerequisites() {
    log "Checking prerequisites..."
    
    # Check Python version
    if ! python3 --version | grep -qE "Python 3\.(9|1[0-9])"; then
        error "Python 3.9+ is required"
        exit 1
    fi
    
    # Check if pytest is installed
    if ! .venv/bin/python -m pytest --version >/dev/null 2>&1; then
        error "pytest is not installed in virtual environment"
        exit 1
    fi
    
    # Check if coverage is installed
    if ! .venv/bin/python -m coverage --version >/dev/null 2>&1; then
        error "coverage is not installed in virtual environment"
        exit 1
    fi
    
    success "Prerequisites check passed"
}

# Setup environment
setup_environment() {
    log "Setting up environment..."
    
    # Change to project root
    cd "$PROJECT_ROOT"
    
    # Set environment variables
    export PYTHONPATH="$PROJECT_ROOT/src:${PYTHONPATH:-}"
    export PYTEST_CONFIG_FILE="$CI_DIR/pytest.ini"
    export COVERAGE_CONFIG_FILE="$CI_DIR/coverage.ini"
    
    # Create necessary directories
    mkdir -p "$REPORTS_DIR/htmlcov"
    mkdir -p "$PROJECT_ROOT/temp"
    mkdir -p "$PROJECT_ROOT/logs"
    
    success "Environment setup complete"
}

# Run linting and formatting checks
run_code_quality_checks() {
    log "Running code quality checks..."
    
    # Run black formatting check
    log "Checking code formatting with black..."
    if ! .venv/bin/python -m black --check --diff src/ tests/; then
        warning "Code formatting issues found. Run 'black src/ tests/' to fix."
    else
        success "Code formatting check passed"
    fi
    
    # Run ruff linting
    log "Running ruff linting..."
    if ! .venv/bin/python -m ruff check src/ tests/; then
        warning "Linting issues found. Run 'ruff check --fix src/ tests/' to fix."
    else
        success "Ruff linting passed"
    fi
    
    # Run mypy type checking
    log "Running mypy type checking..."
    if ! .venv/bin/python -m mypy src/; then
        warning "Type checking issues found"
    else
        success "Type checking passed"
    fi
}

# Run specific test category
run_test_category() {
    local category="$1"
    local description="$2"
    local timeout="${3:-300}"
    
    log "Running $category tests: $description"
    
    local start_time=$(date +%s)
    local test_result=0
    
    case "$category" in
        "unit")
            .venv/bin/python -m pytest tests/domain/ -m "unit" --timeout="$timeout" || test_result=$?
            ;;
        "integration")
            .venv/bin/python -m pytest tests/ -m "integration" --timeout="$timeout" || test_result=$?
            ;;
        "e2e")
            .venv/bin/python -m pytest tests/e2e/ -m "real_data" --timeout="$timeout" || test_result=$?
            ;;
        "contracts")
            .venv/bin/python -m pytest tests/domain/value_objects/ -m "contracts" --timeout="$timeout" || test_result=$?
            ;;
        "architecture")
            .venv/bin/python -m pytest tests/ -m "architecture" --timeout="$timeout" || test_result=$?
            ;;
        *)
            error "Unknown test category: $category"
            return 1
            ;;
    esac
    
    local end_time=$(date +%s)
    local duration=$((end_time - start_time))
    
    if [ $test_result -eq 0 ]; then
        success "$category tests passed in ${duration}s"
    else
        error "$category tests failed in ${duration}s"
    fi
    
    return $test_result
}

# Run all tests with comprehensive reporting
run_comprehensive_tests() {
    log "Running comprehensive test suite..."
    
    local overall_result=0
    local test_categories=(
        "unit:Domain unit tests:300"
        "integration:Integration tests:600"
        "e2e:End-to-end tests:1800"
        "contracts:Contract tests:300"
        "architecture:Architecture compliance:600"
    )
    
    for category_config in "${test_categories[@]}"; do
        IFS=':' read -r category description timeout <<< "$category_config"
        
        if ! run_test_category "$category" "$description" "$timeout"; then
            overall_result=1
        fi
    done
    
    return $overall_result
}

# Generate comprehensive reports
generate_reports() {
    log "Generating comprehensive reports..."
    
    # Run the Python report generator
    .venv/bin/python "$CI_DIR/generate_reports.py" --project-root "$PROJECT_ROOT" --reports-dir "$REPORTS_DIR"
    
    if [ $? -eq 0 ]; then
        success "Reports generated successfully"
    else
        error "Report generation failed"
        return 1
    fi
}

# Cleanup function
cleanup() {
    log "Cleaning up temporary files..."
    
    # Remove temporary files
    find "$PROJECT_ROOT" -name "*.pyc" -delete
    find "$PROJECT_ROOT" -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
    find "$PROJECT_ROOT" -name ".pytest_cache" -type d -exec rm -rf {} + 2>/dev/null || true
    
    success "Cleanup completed"
}

# Main execution
main() {
    local start_time=$(date +%s)
    
    log "🚀 Starting comprehensive CI test run..."
    log "Project root: $PROJECT_ROOT"
    log "Reports directory: $REPORTS_DIR"
    log "Log file: $LOG_FILE"
    
    # Trap to ensure cleanup on exit
    trap cleanup EXIT
    
    # Run all phases
    check_prerequisites
    setup_environment
    run_code_quality_checks
    
    # Run tests
    if run_comprehensive_tests; then
        success "All tests passed!"
    else
        error "Some tests failed!"
    fi
    
    # Generate reports
    generate_reports
    
    # Calculate total time
    local end_time=$(date +%s)
    local total_duration=$((end_time - start_time))
    
    log "🏁 CI test run completed in ${total_duration}s"
    log "📄 Detailed logs available at: $LOG_FILE"
    log "📊 Reports available in: $REPORTS_DIR"
    
    # Show summary
    if [ -f "$REPORTS_DIR/ci_summary_latest.txt" ]; then
        echo ""
        echo "=== CI SUMMARY ==="
        cat "$REPORTS_DIR/ci_summary_latest.txt"
    fi
}

# Handle command line arguments
case "${1:-all}" in
    "unit")
        check_prerequisites
        setup_environment
        run_test_category "unit" "Domain unit tests" 300
        ;;
    "integration")
        check_prerequisites
        setup_environment
        run_test_category "integration" "Integration tests" 600
        ;;
    "e2e")
        check_prerequisites
        setup_environment
        run_test_category "e2e" "End-to-end tests" 1800
        ;;
    "contracts")
        check_prerequisites
        setup_environment
        run_test_category "contracts" "Contract tests" 300
        ;;
    "architecture")
        check_prerequisites
        setup_environment
        run_test_category "architecture" "Architecture compliance" 600
        ;;
    "quality")
        check_prerequisites
        setup_environment
        run_code_quality_checks
        ;;
    "reports")
        check_prerequisites
        setup_environment
        generate_reports
        ;;
    "all"|*)
        main
        ;;
esac