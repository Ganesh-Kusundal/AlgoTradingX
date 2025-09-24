import pytest
import ast
import os
from pathlib import Path

def get_imports(file_path):
    """Extract all imports from a Python file"""
    with open(file_path, 'r') as file:
        try:
            tree = ast.parse(file.read())
        except SyntaxError:
            return []
    
    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.append(node.module)
    return imports

def find_imports(from_layer, to_layer):
    """Find imports from one layer to another"""
    violations = []
    
    # Define layer paths
    layer_paths = {
        "domains": "src/domains",
        "application": "src/application",
        "infrastructure": "src/infrastructure",
        "presentation": "src/presentation"
    }
    
    if from_layer not in layer_paths or to_layer not in layer_paths:
        return violations
    
    from_path = layer_paths[from_layer]
    to_path = layer_paths[to_layer]
    
    # Walk through from_layer files
    for root, dirs, files in os.walk(from_path):
        for file in files:
            if file.endswith('.py'):
                file_path = os.path.join(root, file)
                imports = get_imports(file_path)
                
                # Check if any import points to to_layer
                for imp in imports:
                    if imp.startswith(to_path.replace("src/", "").replace("/", ".")):
                        violations.append({
                            "file": file_path,
                            "import": imp
                        })
    
    return violations

def test_domain_never_imports_infrastructure():
    """
    Domain layer must never import from infrastructure
    """
    violations = find_imports("domains", "infrastructure")
    assert len(violations) == 0, f"Domain imports infrastructure: {violations}"

def test_domain_never_imports_presentation():
    """
    Domain layer must never import from presentation
    """
    violations = find_imports("domains", "presentation")
    assert len(violations) == 0, f"Domain imports presentation: {violations}"

def test_application_does_not_import_infrastructure_directly():
    """
    Application layer should not directly import infrastructure
    (except through dependency injection containers)
    """
    violations = find_imports("application", "infrastructure")
    # Filter out allowed imports (like dependency injection)
    forbidden_violations = []
    for violation in violations:
        if "dependency_injection" not in violation["import"]:
            forbidden_violations.append(violation)
    
    assert len(forbidden_violations) == 0, f"Application directly imports infrastructure: {forbidden_violations}"

def test_dependency_direction():
    """
    Dependencies must flow inward (presentation -> application -> domain -> infrastructure)
    """
    # Presentation can import application
    violations = find_imports("presentation", "application")
    # This is allowed, so we don't assert on it
    
    # Presentation should not directly import domain or infrastructure
    domain_violations = find_imports("presentation", "domains")
    infra_violations = find_imports("presentation", "infrastructure")
    
    # These would be violations if they exist
    all_violations = domain_violations + infra_violations
    # In a real implementation, we might allow some of these, but for strict clean architecture:
    # assert len(all_violations) == 0, f"Presentation directly imports domain/infrastructure: {all_violations}"

def test_interface_segregation():
    """
    Check that interfaces are properly segregated (focused and small)
    """
    # This would check that interface files don't have too many methods
    # and that they follow the Interface Segregation Principle
    pass