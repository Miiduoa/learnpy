# learnpy｜Python Practice Judge

一個用 Python AST 做練習題結構檢查的小工具。

它不會把「程式能跑」當成唯一標準。很多入門題其實有額外要求，例如：

- 必須自己定義函式
- 必須使用迴圈
- 必須做條件判斷
- 不允許用 `eval` / `exec`
- 不允許直接 import 特定模組
- 函式必須接收指定參數

learnpy 會把這些要求寫成 rubric，再用 AST 檢查 submission，最後輸出每一條規則是否通過。

## 為什麼重做

這個 repo 以前是一個功能很多的 Python 教學網站，但真正比較值得保留的不是大型 UI，而是「如何判斷一份程式碼是否符合題目要求」。

所以現在把核心縮小成一個可測試、可解釋的 rule engine。

## 快速執行

不需要第三方套件。

```bash
python -m unittest discover -s tests -v
python cli.py sample/submission.py sample/rubric.json
```

輸出範例：

```text
PASS syntax
PASS required function: summarize
PASS requires for loop
PASS requires if
PASS forbidden call: eval
PASS forbidden call: exec

Score: 100
Result: PASS
```

## Rubric 格式

```json
{
  "required_functions": {
    "summarize": ["values"]
  },
  "requires": ["for_loop", "if"],
  "forbidden_calls": ["eval", "exec"],
  "forbidden_imports": ["os", "subprocess"]
}
```

目前支援：

- `required_functions`
- `requires`
  - `function`
  - `for_loop`
  - `while_loop`
  - `loop`
  - `if`
  - `list_comprehension`
- `forbidden_calls`
- `forbidden_imports`
- `max_top_level_statements`

## 設計

```text
source code
    ↓
ast.parse
    ↓
CodeFacts
    ↓
rubric checks
    ↓
PASS / FAIL details
    ↓
score
```

解析、事實蒐集與 rubric 評分分開，方便單獨測試。

## 不做什麼

這不是完整 online judge，也不執行使用者程式，因此不會判斷所有語意正確性。

例如：

```python
def add(a, b):
    return a - b
```

AST 可以確認函式、參數與語法，但無法只靠結構知道它應該做加法。

這個 repo 的目標是 **structural feedback**，不是把 static analysis 說成完整 correctness proof。

## 專案結構

```text
src/learnpy_judge/
  analyzer.py
  evaluator.py
  model.py
cli.py
sample/
tests/
.github/workflows/test.yml
```
