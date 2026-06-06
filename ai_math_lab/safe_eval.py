"""Restricted AST-based integer and Boolean expression evaluation."""

from __future__ import annotations

import ast
import operator
from collections.abc import Mapping
from typing import Any, Callable


class SafeEvalError(ValueError):
    """Raised when an expression is invalid or outside the safe subset."""


_BINARY: dict[type[ast.operator], Callable[[int, int], int]] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_COMPARISONS: dict[type[ast.cmpop], Callable[[int, int], bool]] = {
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
}


def evaluate(expression: str, variables: Mapping[str, int]) -> bool | int:
    """Interpret an expression without using Python eval."""

    if any(
        not isinstance(name, str)
        or not name.isidentifier()
        or not isinstance(value, int)
        or isinstance(value, bool)
        for name, value in variables.items()
    ):
        raise SafeEvalError("variables must map identifiers to integers")
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise SafeEvalError(f"invalid expression syntax: {exc.msg}") from exc
    return _node(tree.body, variables)


def _node(node: ast.AST, variables: Mapping[str, int]) -> bool | int:
    if isinstance(node, ast.Constant):
        if isinstance(node.value, int) and not isinstance(node.value, bool):
            return node.value
        raise SafeEvalError("only integer constants are allowed")

    if isinstance(node, ast.Name):
        if node.id not in variables:
            raise SafeEvalError(f"undeclared variable: {node.id}")
        return variables[node.id]

    if isinstance(node, ast.BinOp):
        operation = _BINARY.get(type(node.op))
        if operation is None:
            raise SafeEvalError(f"unsupported operator: {type(node.op).__name__}")
        left = _integer_value(_node(node.left, variables))
        right = _integer_value(_node(node.right, variables))
        try:
            return operation(left, right)
        except (ArithmeticError, ValueError) as exc:
            raise SafeEvalError(f"arithmetic failed: {exc}") from exc

    if isinstance(node, ast.UnaryOp):
        value = _node(node.operand, variables)
        if isinstance(node.op, ast.Not):
            return not _boolean_value(value)
        integer = _integer_value(value)
        if isinstance(node.op, ast.UAdd):
            return integer
        if isinstance(node.op, ast.USub):
            return -integer
        raise SafeEvalError(f"unsupported unary operator: {type(node.op).__name__}")

    if isinstance(node, ast.BoolOp):
        if isinstance(node.op, ast.And):
            for child in node.values:
                if not _boolean_value(_node(child, variables)):
                    return False
            return True
        if isinstance(node.op, ast.Or):
            for child in node.values:
                if _boolean_value(_node(child, variables)):
                    return True
            return False
        raise SafeEvalError(f"unsupported Boolean operator: {type(node.op).__name__}")

    if isinstance(node, ast.Compare):
        left = _integer_value(_node(node.left, variables))
        for operation_node, right_node in zip(node.ops, node.comparators):
            operation = _COMPARISONS.get(type(operation_node))
            if operation is None:
                raise SafeEvalError(
                    f"unsupported comparison: {type(operation_node).__name__}"
                )
            right = _integer_value(_node(right_node, variables))
            if not operation(left, right):
                return False
            left = right
        return True

    raise SafeEvalError(f"unsupported syntax: {type(node).__name__}")


def _integer_value(value: Any) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise SafeEvalError("arithmetic operands must be integers")
    return value


def _boolean_value(value: Any) -> bool:
    if not isinstance(value, bool):
        raise SafeEvalError("Boolean operands must be comparisons")
    return value
