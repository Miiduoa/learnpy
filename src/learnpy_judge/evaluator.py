from .analyzer import analyze
from .model import CheckResult, Evaluation


SUPPORTED_REQUIREMENTS = {
    "function",
    "for_loop",
    "while_loop",
    "loop",
    "if",
    "list_comprehension",
}


def evaluate(source: str, rubric: dict) -> Evaluation:
    facts = analyze(source)

    syntax_check = CheckResult(
        name="syntax",
        ok=facts.syntax_ok,
        detail="valid Python syntax" if facts.syntax_ok else facts.syntax_error or "syntax error",
    )

    if not facts.syntax_ok:
        return Evaluation(checks=(syntax_check,))

    checks = [syntax_check]

    function_map = {
        function.name: function
        for function in facts.functions
    }

    for name, required_parameters in rubric.get("required_functions", {}).items():
        function = function_map.get(name)
        exists = function is not None
        checks.append(
            CheckResult(
                name=f"required function: {name}",
                ok=exists,
                detail="found" if exists else "missing",
            )
        )

        if function is not None:
            expected = tuple(required_parameters)
            actual = function.parameters
            checks.append(
                CheckResult(
                    name=f"parameters: {name}",
                    ok=actual == expected,
                    detail=f"expected={expected}, actual={actual}",
                )
            )

    for requirement in rubric.get("requires", []):
        if requirement not in SUPPORTED_REQUIREMENTS:
            checks.append(
                CheckResult(
                    name=f"requires {requirement}",
                    ok=False,
                    detail="unsupported rubric requirement",
                )
            )
            continue

        ok, detail = _check_requirement(requirement, facts)
        checks.append(
            CheckResult(
                name=f"requires {requirement.replace('_', ' ')}",
                ok=ok,
                detail=detail,
            )
        )

    for forbidden in rubric.get("forbidden_calls", []):
        matching = [
            call for call in facts.calls
            if call == forbidden or call.startswith(f"{forbidden}.")
        ]
        checks.append(
            CheckResult(
                name=f"forbidden call: {forbidden}",
                ok=not matching,
                detail="not used" if not matching else f"found {matching}",
            )
        )

    for forbidden in rubric.get("forbidden_imports", []):
        found = forbidden in facts.imports
        checks.append(
            CheckResult(
                name=f"forbidden import: {forbidden}",
                ok=not found,
                detail="not imported" if not found else "imported",
            )
        )

    max_statements = rubric.get("max_top_level_statements")
    if max_statements is not None:
        checks.append(
            CheckResult(
                name="max top-level statements",
                ok=facts.top_level_statements <= max_statements,
                detail=f"{facts.top_level_statements} <= {max_statements}",
            )
        )

    return Evaluation(checks=tuple(checks))


def _check_requirement(requirement, facts):
    if requirement == "function":
        return bool(facts.functions), f"count={len(facts.functions)}"
    if requirement == "for_loop":
        return facts.for_loops > 0, f"count={facts.for_loops}"
    if requirement == "while_loop":
        return facts.while_loops > 0, f"count={facts.while_loops}"
    if requirement == "loop":
        total = facts.for_loops + facts.while_loops
        return total > 0, f"count={total}"
    if requirement == "if":
        return facts.if_statements > 0, f"count={facts.if_statements}"
    if requirement == "list_comprehension":
        return facts.list_comprehensions > 0, f"count={facts.list_comprehensions}"

    return False, "unsupported"
