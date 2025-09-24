# 🏗️ Pull Request Template - Clean Architecture Compliance

## 📋 Architecture & Code Quality Checklist

**Before submitting this PR, ensure all items are checked:**

### 🎯 **Core Architecture Compliance**
- [ ] **Ports & Adapters Pattern**: Changes follow clean architecture boundaries
- [ ] **Dependency Inversion**: Core depends only on interfaces (ports), not concretions
- [ ] **Single Responsibility**: Each module has one clear purpose
- [ ] **Information Hiding**: Implementation details are properly encapsulated

### 🔧 **Code Organization**
- [ ] **Naming Conventions**: Uses domain-specific names, no generic "Manager/Handler/Service"
- [ ] **File Organization**: Follows established folder structure (app/, core/, adapters/, etc.)
- [ ] **Import Hygiene**: No circular dependencies, proper import organization
- [ ] **No Duplication**: No code smells (Shotgun Surgery, Duplicate Code, Speculative Generality)

### 📊 **Data & Performance**
- [ ] **DuckDB Optimization**: Uses read-only connections, proper query patterns
- [ ] **Append-Only Data**: Parquet files are immutable, append-only
- [ ] **Meta Catalog**: Symbol metadata is cached and up-to-date
- [ ] **Performance**: No N+1 queries, efficient data access patterns

### 🧪 **Testing Requirements**
- [ ] **Unit Tests**: Pure functions have unit tests (core/ logic)
- [ ] **Integration Tests**: Adapters have integration tests
- [ ] **Test Coverage**: Maintains 80%+ coverage threshold
- [ ] **Test Determinism**: Tests are deterministic and repeatable

### 🔒 **Quality Gates**
- [ ] **Type Hints**: All new code has proper type annotations
- [ ] **Linting**: Passes ruff check with no violations
- [ ] **Formatting**: Code formatted with black
- [ ] **Static Analysis**: Passes mypy type checking

### 📚 **Documentation**
- [ ] **Code Comments**: Complex logic is documented
- [ ] **Interface Documentation**: Public interfaces have docstrings
- [ ] **Architecture Decisions**: ADR updated if architectural changes
- [ ] **Breaking Changes**: Documented in PR description

### �� **Strategy & Scanner Plugin System**
- [ ] **Registry Compliance**: New strategies/scanners use registry pattern
- [ ] **Contract Compliance**: Follows Signal/ScanResult interfaces
- [ ] **Configuration**: Includes config validation
- [ ] **Error Handling**: Proper error handling for edge cases

### 🔍 **Observability & Risk Controls**
- [ ] **Logging**: Appropriate logging levels and structured logging
- [ ] **Metrics**: Performance metrics captured where relevant
- [ ] **Risk Controls**: Position sizing and risk management implemented
- [ ] **Eventing**: Domain events properly published

---

## 📝 **PR Description Template**

### **What Changed**
- [ ] **Feature/Bug Fix**: Describe the change
- [ ] **Impact**: What components are affected
- [ ] **Testing**: How was it tested

### **Architecture Compliance**
- [ ] **Clean Boundaries**: Changes respect architectural layers
- [ ] **No Leaky Abstractions**: Implementation details don't leak
- [ ] **Plugin Compatibility**: Maintains backward compatibility

### **Breaking Changes**
- [ ] **API Changes**: List any breaking changes
- [ ] **Migration Path**: How to migrate existing usage
- [ ] **Deprecation**: Proper deprecation notices

### **Performance Impact**
- [ ] **Query Performance**: Impact on database queries
- [ ] **Memory Usage**: Memory footprint changes
- [ ] **CPU Usage**: Processing overhead changes

### **Security Considerations**
- [ ] **Input Validation**: Proper input validation
- [ ] **Authentication/Authorization**: Security controls maintained
- [ ] **Data Protection**: Sensitive data handling

---

## 🎯 **Quick Code Review Checklist**

**Reviewer should verify:**
- [ ] **Architecture**: Changes follow clean architecture principles
- [ ] **Tests**: Adequate test coverage for changes
- [ ] **Quality**: Passes all automated quality gates
- [ ] **Documentation**: Updated documentation as needed
- [ ] **Performance**: No performance regressions
- [ ] **Security**: No security vulnerabilities introduced

---

## 📊 **CI/CD Status**
- [ ] **Linting**: ✅ ruff check passed
- [ ] **Formatting**: ✅ black formatting passed
- [ ] **Type Checking**: ✅ mypy passed
- [ ] **Unit Tests**: ✅ pytest unit tests passed
- [ ] **Integration Tests**: ✅ pytest integration tests passed
- [ ] **Coverage**: ✅ 80%+ coverage maintained

---

## 🔗 **Related Issues/PRs**
- Closes # (issue numbers)
- Related to # (related issues)

## 📸 **Screenshots/Logs**
(If applicable, add screenshots or relevant logs)

---

## ✅ **Approval Checklist**

**Author:** All checkboxes above are checked

**Reviewer:** All code review checklist items verified

**Maintainer:** Architecture compliance confirmed

---

*This PR template ensures Clean Architecture principles are maintained and code quality standards are met.*
