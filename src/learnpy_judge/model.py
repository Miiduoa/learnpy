from dataclasses import dataclass, field


@dataclass(frozen=True)
class FunctionFact:
    name: str
    parameters: tuple[str, ...]


@dataclass(frozen=True)
class CodeFacts:
    syntax_ok: bool
    syntax_error: str | None = None
    functions: tuple[FunctionFact, ...] = ()
    for_loops: int = 0
    while_loops: int = 0
    if_statements: int = 0
    list_comprehensions: int = 0
    imports: tuple[str, ...] = ()
    calls: tuple[str, ...] = ()
    top_level_statements: int = 0


@dataclass(frozen=True)
class CheckResult:
    name: str
    ok: bool
    detail: str


@dataclass(frozen=True)
class Evaluation:
    checks: tuple[CheckResult, ...] = field(default_factory=tuple)

    @property
    def passed(self) -> bool:
        return all(check.ok for check in self.checks)

    @property
    def score(self) -> int:
        if not self.checks:
            return 100
        passed = sum(check.ok for check in self.checks)
        return round(passed / len(self.checks) * 100)
