import ast

from .model import CodeFacts, FunctionFact


class _Collector(ast.NodeVisitor):
    def __init__(self):
        self.functions: list[FunctionFact] = []
        self.for_loops = 0
        self.while_loops = 0
        self.if_statements = 0
        self.list_comprehensions = 0
        self.imports: set[str] = set()
        self.calls: set[str] = set()

    def visit_FunctionDef(self, node: ast.FunctionDef):
        parameters = tuple(
            argument.arg
            for argument in (
                list(node.args.posonlyargs)
                + list(node.args.args)
                + list(node.args.kwonlyargs)
            )
        )
        self.functions.append(
            FunctionFact(name=node.name, parameters=parameters)
        )
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):
        parameters = tuple(
            argument.arg
            for argument in (
                list(node.args.posonlyargs)
                + list(node.args.args)
                + list(node.args.kwonlyargs)
            )
        )
        self.functions.append(
            FunctionFact(name=node.name, parameters=parameters)
        )
        self.generic_visit(node)

    def visit_For(self, node: ast.For):
        self.for_loops += 1
        self.generic_visit(node)

    def visit_AsyncFor(self, node: ast.AsyncFor):
        self.for_loops += 1
        self.generic_visit(node)

    def visit_While(self, node: ast.While):
        self.while_loops += 1
        self.generic_visit(node)

    def visit_If(self, node: ast.If):
        self.if_statements += 1
        self.generic_visit(node)

    def visit_ListComp(self, node: ast.ListComp):
        self.list_comprehensions += 1
        self.generic_visit(node)

    def visit_Import(self, node: ast.Import):
        for alias in node.names:
            self.imports.add(alias.name.split(".")[0])
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom):
        if node.module:
            self.imports.add(node.module.split(".")[0])
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call):
        name = call_name(node.func)
        if name:
            self.calls.add(name)
        self.generic_visit(node)


def call_name(node: ast.expr) -> str | None:
    if isinstance(node, ast.Name):
        return node.id

    if isinstance(node, ast.Attribute):
        parts = []
        current: ast.AST = node
        while isinstance(current, ast.Attribute):
            parts.append(current.attr)
            current = current.value

        if isinstance(current, ast.Name):
            parts.append(current.id)
            return ".".join(reversed(parts))

    return None


def analyze(source: str) -> CodeFacts:
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        message = f"{exc.msg} at line {exc.lineno}"
        return CodeFacts(
            syntax_ok=False,
            syntax_error=message,
        )

    collector = _Collector()
    collector.visit(tree)

    return CodeFacts(
        syntax_ok=True,
        functions=tuple(collector.functions),
        for_loops=collector.for_loops,
        while_loops=collector.while_loops,
        if_statements=collector.if_statements,
        list_comprehensions=collector.list_comprehensions,
        imports=tuple(sorted(collector.imports)),
        calls=tuple(sorted(collector.calls)),
        top_level_statements=len(tree.body),
    )
