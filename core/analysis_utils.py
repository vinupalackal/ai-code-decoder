import ast
from typing import Dict, Any


def analyze_code_structure(code: str) -> Dict[str, Any]:
    """Simple static analysis using ast to extract basic metrics."""
    if not code.strip():
        return {}

    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return {
            "error": f"SyntaxError while parsing code: {e}",
        }

    num_functions = 0
    num_classes = 0
    num_imports = 0

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            num_functions += 1
        elif isinstance(node, ast.ClassDef):
            num_classes += 1
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            num_imports += 1

    # Count non-empty lines
    lines = [l for l in code.splitlines() if l.strip()]
    num_lines = len(lines)

    return {
        "num_lines": num_lines,
        "num_functions": num_functions,
        "num_classes": num_classes,
        "num_imports": num_imports,
    }
