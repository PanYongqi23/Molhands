"""Run model-authored RDKit snippets in a restricted subprocess."""

from __future__ import annotations

import ast
import contextlib
import io
import json
import sys
from typing import Any

ALLOWED_IMPORT_ROOTS = {"rdkit"}
BANNED_NAMES = {
    "__builtins__",
    "__import__",
    "breakpoint",
    "compile",
    "eval",
    "exec",
    "getattr",
    "globals",
    "help",
    "input",
    "locals",
    "open",
    "setattr",
    "vars",
}
SAFE_BUILTINS = {
    "Exception": Exception,
    "ValueError": ValueError,
    "abs": abs,
    "all": all,
    "any": any,
    "bool": bool,
    "dict": dict,
    "enumerate": enumerate,
    "float": float,
    "int": int,
    "len": len,
    "list": list,
    "max": max,
    "min": min,
    "range": range,
    "round": round,
    "set": set,
    "sorted": sorted,
    "str": str,
    "sum": sum,
    "tuple": tuple,
    "zip": zip,
}


class CodePolicyError(ValueError):
    pass


def _validate(code: str) -> ast.Module:
    tree = ast.parse(code, filename="<model-rdkit-code>", mode="exec")
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.split(".")[0] not in ALLOWED_IMPORT_ROOTS:
                    raise CodePolicyError(f"import is not allowed: {alias.name}")
        elif isinstance(node, ast.ImportFrom):
            root = (node.module or "").split(".")[0]
            if root not in ALLOWED_IMPORT_ROOTS:
                raise CodePolicyError(f"import is not allowed: {node.module}")
        elif isinstance(node, ast.Name) and node.id in BANNED_NAMES:
            raise CodePolicyError(f"name is not allowed: {node.id}")
        elif isinstance(node, ast.Attribute) and node.attr.startswith("_"):
            raise CodePolicyError(
                f"private attributes are not allowed: {node.attr}"
            )
    return tree


def _import(name, globals=None, locals=None, fromlist=(), level=0):
    if name.split(".")[0] not in ALLOWED_IMPORT_ROOTS:
        raise CodePolicyError(f"import is not allowed: {name}")
    return __import__(name, globals, locals, fromlist, level)


def execute(code: str) -> dict[str, Any]:
    try:
        tree = _validate(code)
        namespace: dict[str, Any] = {"__builtins__": {**_SAFE_BUILTINS, "__import__": _import}}
        output_buffer = io.StringIO()
        with contextlib.redirect_stdout(output_buffer), contextlib.redirect_stderr(
            output_buffer
        ):
            exec(  # noqa: S102 - AST policy restricts the untrusted snippet.
                compile(tree, "<model-rdkit-code>", "exec"),
                namespace,
            )
        value = namespace.get("result_smiles")
        if isinstance(value, str):
            structures = [value]
        elif isinstance(value, (list, tuple)) and all(
            isinstance(item, str) for item in value
        ):
            structures = list(value)
        else:
            raise CodePolicyError(
                "code must assign result_smiles to a SMILES string or list of strings"
            )
        return {
            "ok": True,
            "structures": structures,
            "captured_output": output_buffer.getvalue()[:2000],
        }
    except Exception as exc:  # noqa: BLE001 - report all model-code failures.
        return {
            "ok": False,
            "error_type": type(exc).__name__,
            "message": str(exc)[:2000],
        }


_SAFE_BUILTINS = SAFE_BUILTINS


def main() -> None:
    payload = json.loads(sys.stdin.read())
    print(json.dumps(execute(str(payload.get("code") or "")), sort_keys=True))


if __name__ == "__main__":
    main()
