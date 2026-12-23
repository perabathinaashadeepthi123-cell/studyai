"""Hybrid AI Doubt Solver Engine.

Works 100% offline out-of-the-box with:
1. Safe AST math expression evaluator
2. RAG-style retrieval against StudyAI SQLite learning materials
3. Rich curated multi-subject concept knowledge base
4. Structured step-by-step tutor formatting + clickable follow-ups

When OPENAI_API_KEY or GEMINI_API_KEY is configured, seamlessly routes
to the live LLM API with a Socratic tutor system prompt, falling back
gracefully if the network call fails.
"""
import ast
import json
import operator
import re
import urllib.error
import urllib.request
from .config import GEMINI_API_KEY, GEMINI_MODEL, OPENAI_API_KEY, OPENAI_MODEL

_STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
    "in", "on", "at", "to", "for", "of", "with", "by", "from", "as", "into",
    "what", "why", "how", "when", "where", "who", "which", "can", "could",
    "would", "should", "do", "does", "did", "me", "my", "you", "your", "i",
    "explain", "tell", "about", "please", "help", "understand", "give", "an",
    "example", "simple", "terms", "step", "difference", "between", "and", "or",
}

_CONCEPT_KB = [
    {
        "keywords": ["binary search", "log n", "divide and conquer", "sorted array"],
        "topic": "Binary Search",
        "subject": "Data Structures & Algorithms",
        "answer": """### Binary Search — Intuition & Complexity

**Core Idea:** Binary Search finds a target in a **sorted** collection by cutting the remaining search space **in half** on every step.

**Step-by-Step Algorithm:**
1. Set `low = 0` and `high = len(arr) - 1`.
2. While `low <= high`, compute `mid = (low + high) // 2`.
3. If `arr[mid] == target`, return `mid`.
4. If `arr[mid] < target`, discard the left half (`low = mid + 1`).
5. Otherwise, discard the right half (`high = mid - 1`).

```python
def binary_search(arr, target):
    low, high = 0, len(arr) - 1
    while low <= high:
        mid = (low + high) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1
```

**Complexity:**
- **Time:** `O(log n)` (worst & average), `O(1)` (best)
- **Space:** `O(1)` iterative, `O(log n)` recursive

**Common Pitfall:** Forgetting that the input array **must be sorted** first, or causing infinite loops by writing `low = mid` instead of `low = mid + 1`.""",
        "followups": [
            "Show me a dry run of binary search on [2, 5, 8, 12, 16, 23, 38]",
            "How does binary search compare to linear search?",
            "How do I avoid integer overflow when computing mid?",
        ],
    },
    {
        "keywords": ["big o", "time complexity", "space complexity", "asymptotic", "o(n)", "o(n^2)"],
        "topic": "Big-O Complexity",
        "subject": "Data Structures & Algorithms",
        "answer": """### Understanding Big-O Notation

**Big-O** describes how an algorithm's runtime or memory **grows** as the input size `n` becomes very large.

| Complexity | Name | Example |
|---|---|---|
| `O(1)` | Constant | Array index access, hash table lookup |
| `O(log n)` | Logarithmic | Binary search |
| `O(n)` | Linear | Single loop through an array |
| `O(n log n)` | Linearithmic | Merge sort, Timsort |
| `O(n²)` | Quadratic | Nested loops (bubble sort, pair comparisons) |
| `O(2ⁿ)` | Exponential | Naive recursive Fibonacci |

**How to Compute Big-O in 3 Steps:**
1. Count how many times each loop or recursive call executes relative to `n`.
2. **Drop constants** (`3n + 10` → `O(n)`).
3. **Keep only the dominant term** (`n² + 5n` → `O(n²)`).

**Quick Tip:** If each step cuts the problem size by a constant factor (like `n/2`), think `O(log n)`.""",
        "followups": [
            "What is the time complexity of nested loops?",
            "Give me a real example of O(n log n)",
            "What is the difference between O(n) and O(1) space?",
        ],
    },
    {
        "keywords": ["derivative", "differentiation", "power rule", "chain rule", "calculus", "slope"],
        "topic": "Derivatives & Calculus",
        "subject": "Mathematics",
        "answer": """### Derivatives — Rate of Change

A **derivative** $f'(x)$ measures the **instantaneous rate of change** (slope of the tangent line) of a function at any point $x$.

**Essential Rules:**
1. **Power Rule:** $\\frac{d}{dx}(x^n) = n x^{n-1}$
2. **Constant Rule:** $\\frac{d}{dx}(c) = 0$
3. **Sum Rule:** $(f + g)' = f' + g'$
4. **Product Rule:** $(fg)' = f'g + fg'$
5. **Chain Rule:** $\\frac{d}{dx}[f(g(x))] = f'(g(x)) \\cdot g'(x)$

**Worked Example:** Differentiate $f(x) = 3x^4 - 5x^2 + 7$:
- Apply Power Rule term by term:
  - $3x^4 \\rightarrow 12x^3$
  - $-5x^2 \\rightarrow -10x$
  - $7 \\rightarrow 0$
- **Result:** $f'(x) = 12x^3 - 10x$

**Common Pitfall:** On the Chain Rule, students often forget to multiply by the derivative of the *inner* function $g'(x)$.""",
        "followups": [
            "Explain the chain rule with an example",
            "What is the geometric meaning of a derivative?",
            "How do derivatives connect to integration?",
        ],
    },
    {
        "keywords": ["eigenvalue", "eigenvector", "matrix", "determinant", "linear algebra"],
        "topic": "Eigenvalues & Matrices",
        "subject": "Mathematics",
        "answer": """### Eigenvalues & Eigenvectors

For a square matrix $A$, a nonzero vector $\\mathbf{v}$ is an **eigenvector** if transforming it by $A$ only **scales** it (doesn't change its direction):

$$A\\mathbf{v} = \\lambda \\mathbf{v}$$

Here $\\lambda$ is the **eigenvalue** (the scaling factor).

**How to Find Them:**
1. Form the characteristic equation: $\\det(A - \\lambda I) = 0$.
2. Solve the polynomial for $\\lambda$ to get the eigenvalues.
3. For each $\\lambda$, substitute back into $(A - \\lambda I)\\mathbf{v} = 0$ and solve for $\\mathbf{v}$.

**Why It Matters:** Eigenvalues power Google's PageRank, PCA dimensionality reduction in Machine Learning, and structural vibration analysis.""",
        "followups": [
            "Walk me through finding eigenvalues of a 2x2 matrix",
            "What does a determinant of 0 mean?",
            "How is PCA related to eigenvectors?",
        ],
    },
    {
        "keywords": ["quadratic", "discriminant", "roots", "parabola"],
        "topic": "Quadratic Equations",
        "subject": "Mathematics",
        "answer": """### Solving Quadratic Equations

A quadratic equation has the form $ax^2 + bx + c = 0$ (with $a \\neq 0$).

**Quadratic Formula:**
$$x = \\frac{-b \\pm \\sqrt{b^2 - 4ac}}{2a}$$

**Discriminant** $D = b^2 - 4ac$ tells you the nature of the roots:
- $D > 0$: Two distinct real roots
- $D = 0$: One repeated real root (vertex touches the x-axis)
- $D < 0$: Two complex conjugate roots

**Worked Example:** Solve $x^2 - 5x + 6 = 0$:
- $a=1, b=-5, c=6 \\Rightarrow D = 25 - 24 = 1$
- $x = \\frac{5 \\pm 1}{2} \\Rightarrow x = 3$ or $x = 2$.""",
        "followups": [
            "How do I complete the square?",
            "Give me a quadratic equation with complex roots",
        ],
    },
    {
        "keywords": ["newton", "force", "acceleration", "f=ma", "inertia", "momentum", "physics"],
        "topic": "Newton's Laws of Motion",
        "subject": "Physics",
        "answer": """### Newton's Three Laws of Motion

1. **First Law (Inertia):** An object remains at rest or in uniform motion unless acted upon by a net external force.
2. **Second Law (Dynamics):** Net force equals mass times acceleration:
   $$F_{\\text{net}} = m \\cdot a$$
   Units: `1 Newton (N) = 1 kg·m/s²`
3. **Third Law (Action–Reaction):** For every action force, there is an equal and opposite reaction force acting on the *other* body.

**Worked Example:** A `5 kg` box accelerates at `3 m/s²`. What is the net force?
- $F = m \\cdot a = 5 \\times 3 = 15\\text{ N}$.

**Common Pitfall:** Action and reaction forces **do not cancel out** because they act on *different* objects!""",
        "followups": [
            "Why don't action-reaction forces cancel each other?",
            "Explain kinetic vs potential energy",
            "How does friction affect F = ma?",
        ],
    },
    {
        "keywords": ["ohm", "voltage", "current", "resistance", "circuit", "series", "parallel", "kirchhoff"],
        "topic": "Circuits & Ohm's Law",
        "subject": "Physics",
        "answer": """### Ohm's Law & Circuit Analysis

**Ohm's Law** relates voltage ($V$), current ($I$), and resistance ($R$):
$$V = I \\cdot R$$

**Power Formula:** $P = V \\cdot I = I^2 R = \\frac{V^2}{R}$

**Series vs. Parallel Resistors:**
- **Series:** Same current through each; total resistance adds up: $R_{\\text{eq}} = R_1 + R_2 + \\dots$
- **Parallel:** Same voltage across each; reciprocal adds up: $\\frac{1}{R_{\\text{eq}}} = \\frac{1}{R_1} + \\frac{1}{R_2} + \\dots$

**Quick Check:** Two `10 Ω` resistors in parallel give $R_{\\text{eq}} = 5\\,\\Omega$ (less than the smallest branch resistor!).""",
        "followups": [
            "Explain Kirchhoff's Voltage Law with an example",
            "What happens to current if resistance doubles?",
        ],
    },
    {
        "keywords": ["sql", "join", "inner join", "left join", "primary key", "foreign key", "normalization", "database"],
        "topic": "SQL & Databases",
        "subject": "Computer Science & Python",
        "answer": """### SQL Joins & Relational Design

**Common JOIN Types:**
- **`INNER JOIN`**: Returns only rows that have matching keys in **both** tables.
- **`LEFT JOIN`**: Returns **all** rows from the left table and matched rows from the right (`NULL` if no match).
- **`RIGHT JOIN`**: Returns all rows from the right table and matched rows from the left.

```sql
SELECT s.name, q.title, a.score_pct
FROM users s
LEFT JOIN quiz_attempts a ON a.user_id = s.id
LEFT JOIN quizzes q ON q.id = a.quiz_id
ORDER BY a.score_pct DESC;
```

**Normalization Quick Guide:**
- **1NF:** Atomic values (no comma-separated lists in cells).
- **2NF:** No partial dependency on part of a composite key.
- **3NF:** No transitive dependency between non-key columns.""",
        "followups": [
            "Difference between WHERE and HAVING in SQL?",
            "What is a database index and when should I add one?",
        ],
    },
    {
        "keywords": ["python", "list comprehension", "decorator", "recursion", "oop", "class", "object"],
        "topic": "Python & Programming",
        "subject": "Computer Science & Python",
        "answer": """### Python Core Concepts Made Clear

**1. List Comprehensions** — concise, readable list building:
```python
squares = [x**2 for x in range(10) if x % 2 == 0]
# [0, 4, 16, 36, 64]
```

**2. Recursion** — always requires two pieces:
- A **base case** that stops the recursion.
- A **recursive step** that moves closer to the base case.

```python
def factorial(n):
    if n <= 1:
        return 1
    return n * factorial(n - 1)
```

**3. Object-Oriented Programming (OOP):**
- **Encapsulation**: bundle data and methods inside a class.
- **Inheritance**: reuse behavior from a parent class.
- **Polymorphism**: different classes share the same method interface.""",
        "followups": [
            "Explain Python decorators with a simple example",
            "When should I use a dictionary vs a list?",
            "What is the difference between == and is in Python?",
        ],
    },
    {
        "keywords": ["photosynthesis", "chloroplast", "atp", "cellular respiration", "mitochondria", "dna", "rna"],
        "topic": "Cell Biology & Energy",
        "subject": "Biology & Life Sciences",
        "answer": """### Photosynthesis vs. Cellular Respiration

These two reactions are **biological mirrors** that cycle energy and matter:

**Photosynthesis** (occurs in **chloroplasts**):
$$6CO_2 + 6H_2O + \\text{Light} \\rightarrow C_6H_{12}O_6 + 6O_2$$
- **Light reactions** (thylakoids): split water, release $O_2$, produce `ATP` and `NADPH`.
- **Calvin cycle** (stroma): fixes $CO_2$ into glucose.

**Cellular Respiration** (occurs in cytoplasm & **mitochondria**):
$$C_6H_{12}O_6 + 6O_2 \\rightarrow 6CO_2 + 6H_2O + \\sim 30\\text{–}32\\text{ ATP}$$
- Stages: Glycolysis → Citric Acid (Krebs) Cycle → Oxidative Phosphorylation (Electron Transport Chain).""",
        "followups": [
            "Where does the Calvin cycle happen?",
            "Explain DNA replication in simple steps",
        ],
    },
    {
        "keywords": ["molarity", "mole", "ph", "acid", "base", "covalent", "ionic", "bond", "chemistry"],
        "topic": "Chemical Bonding & Solutions",
        "subject": "Chemistry",
        "answer": """### Bonding, Moles & pH Essentials

**Ionic vs. Covalent Bonds:**
- **Ionic**: Electrons are **transferred** (typically metal + nonmetal, e.g., `NaCl`).
- **Covalent**: Electrons are **shared** between nonmetals (e.g., `H₂O`, `CO₂`).

**Key Solution Formulas:**
- **Molarity:** $M = \\frac{\\text{moles of solute}}{\\text{liters of solution}}$
- **Dilution:** $M_1 V_1 = M_2 V_2$
- **pH Scale:** $\\text{pH} = -\\log_{10}[H^+]$
  - `< 7`: Acidic | `= 7`: Neutral | `> 7`: Basic

**Quick Example:** If $[H^+] = 10^{-3}\\text{ M}$, then $\\text{pH} = 3$ (acidic).""",
        "followups": [
            "How do I balance chemical equations quickly?",
            "Explain polar vs nonpolar covalent bonds",
        ],
    },
    {
        "keywords": ["machine learning", "overfitting", "underfitting", "gradient descent", "neural network", "bias", "variance"],
        "topic": "Machine Learning Foundations",
        "subject": "AI & Machine Learning",
        "answer": """### Overfitting, Underfitting & Gradient Descent

**Bias–Variance Tradeoff:**
- **Underfitting (High Bias):** Model is too simple to capture patterns — performs poorly on *both* training and test data.
- **Overfitting (High Variance):** Model memorizes training noise — great on training data, poor on unseen test data.
  - **Fixes:** More data, regularization (`L1`/`L2`), dropout, simpler model, cross-validation.

**Gradient Descent Update Rule:**
$$\\theta := \\theta - \\alpha \\nabla J(\\theta)$$
- $\\alpha$ is the **learning rate**: too large causes divergence; too small converges slowly.

**Best Practice:** Always evaluate on a held-out **validation/test split** before trusting your model accuracy!""",
        "followups": [
            "What is the difference between supervised and unsupervised learning?",
            "How does L2 regularization prevent overfitting?",
        ],
    },
    {
        "keywords": ["thesis", "essay", "grammar", "active voice", "passive voice", "rhetoric", "writing"],
        "topic": "Academic Writing & Rhetoric",
        "subject": "English & Communication",
        "answer": """### Strong Academic Writing & Structure

**The PEEL Paragraph Framework:**
- **P — Point:** State a clear topic sentence supporting your thesis.
- **E — Evidence:** Cite data, a quote, or a concrete example.
- **E — Explain:** Analyze *how* the evidence proves your point.
- **L — Link:** Connect back to the thesis or transition to the next idea.

**Active vs. Passive Voice:**
- *Passive:* "The experiment was completed by the students."
- *Active (stronger):* "The students completed the experiment."

**Quick Checklist:** Lead with a **specific, arguable thesis** and cut filler phrases like *"in order to"* → *"to"*.""",
        "followups": [
            "Help me strengthen a thesis statement about AI in education",
            "Give examples of strong transition words",
        ],
    },
]

_SAFE_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
    ast.Mod: operator.mod,
}


def _safe_eval_expr(expr: str):
    node = ast.parse(expr, mode="eval").body

    def _eval(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in _SAFE_OPS:
            left = _eval(n.left)
            right = _eval(n.right)
            if isinstance(n.op, ast.Pow) and abs(right) > 100:
                raise ValueError("Exponent too large")
            return _SAFE_OPS[type(n.op)](left, right)
        if isinstance(n, ast.UnaryOp) and type(n.op) in _SAFE_OPS:
            return _SAFE_OPS[type(n.op)](_eval(n.operand))
        raise ValueError("Unsupported expression")

    return _eval(node)


def _try_math_solver(question: str):
    # Extract arithmetic expression such as "what is (12 + 8) * 3?" or "calculate 2^10"
    cleaned = question.lower().replace("^", "**").replace("×", "*").replace("÷", "/")
    match = re.search(r"((?:\d+(?:\.\d+)?|\()[\d\s+\-*/().%]+(?:\d|\)))", cleaned)
    if not match:
        return None
    expr = match.group(1).strip()
    if not any(op in expr for op in ["+", "-", "*", "/", "%"]):
        return None
    if len(expr) > 60:
        return None
    try:
        result = _safe_eval_expr(expr)
        if isinstance(result, float):
            result_str = f"{result:.6g}"
        else:
            result_str = str(result)
        pretty_expr = expr.replace("**", "^")
        return {
            "answer": (
                f"### Step-by-Step Calculation\n\n"
                f"**Expression:** `{pretty_expr}`\n\n"
                f"**Result:** **`{result_str}`**\n\n"
                f"I evaluated this using standard order of operations (**PEMDAS**: Parentheses → Exponents → Multiplication/Division → Addition/Subtraction).\n\n"
                f"Want to double-check a word problem or algebraic variation of this expression? Share it below!"
            ),
            "topic_tag": "Quantitative Problem",
            "engine_source": "studyai-math-solver",
            "followups": [
                "Explain the order of operations (PEMDAS)",
                "Give me a similar practice problem",
            ],
        }
    except Exception:
        return None


def _tokenize(text: str) -> set[str]:
    words = re.findall(r"[a-z0-9_+#]+", text.lower())
    return {w for w in words if len(w) > 1 and w not in _STOPWORDS}


def _call_openai(prompt: str, context_snippet: str, history: list) -> str | None:
    if not OPENAI_API_KEY:
        return None
    messages = [
        {
            "role": "system",
            "content": (
                "You are StudyAI Tutor, a warm, precise, encouraging academic tutor. "
                "Explain clearly using markdown headings, bullet points, worked examples, "
                "and highlight common pitfalls. Ground answers in this course snippet when relevant:\n"
                f"{context_snippet[:1500]}"
            ),
        }
    ]
    for h in history[-6:]:
        role = "user" if h["sender"] == "student" else "assistant"
        messages.append({"role": role, "content": h["content"]})
    messages.append({"role": "user", "content": prompt})

    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps({
            "model": OPENAI_MODEL,
            "messages": messages,
            "temperature": 0.4,
            "max_tokens": 700,
        }).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {OPENAI_API_KEY}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"]
    except (urllib.error.URLError, KeyError, IndexError, TimeoutError, json.JSONDecodeError):
        return None


def _call_gemini(prompt: str, context_snippet: str, history: list | None = None) -> tuple[str | None, str]:
    if not GEMINI_API_KEY:
        return None, ""
    history = history or []
    models_to_try = [GEMINI_MODEL]
    for fallback_model in ("gemini-3.8-flash", "gemini-3.5-flash-lite"):
        if fallback_model not in models_to_try:
            models_to_try.append(fallback_model)

    system_instruction = (
        "You are StudyAI Tutor, a clear, encouraging academic tutor. "
        "Structure responses in Markdown with intuition, step-by-step explanation, "
        "a worked example, and one common pitfall."
    )
    if context_snippet:
        system_instruction += f"\n\nRelevant StudyAI lesson context:\n{context_snippet[:1500]}"

    contents = []
    for h in history[-6:]:
        role = "user" if h.get("sender") == "student" else "model"
        contents.append({"role": role, "parts": [{"text": h.get("content", "")}]})
    contents.append({"role": "user", "parts": [{"text": prompt}]})

    payload = json.dumps({
        "systemInstruction": {"parts": [{"text": system_instruction}]},
        "contents": contents,
    }).encode("utf-8")

    for model in models_to_try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        req = urllib.request.Request(
            url,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": GEMINI_API_KEY,
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["candidates"][0]["content"]["parts"][0]["text"], model
        except (urllib.error.URLError, KeyError, IndexError, TimeoutError, json.JSONDecodeError):
            continue
    return None, ""


def _search_materials(conn, query_tokens: set[str], subject_id=None):
    if subject_id:
        rows = conn.execute(
            """SELECT m.*, s.name AS subject_name
               FROM materials m JOIN subjects s ON s.id = m.subject_id
               WHERE m.subject_id = ?""",
            (subject_id,),
        ).fetchall()
    else:
        rows = conn.execute(
            """SELECT m.*, s.name AS subject_name
               FROM materials m JOIN subjects s ON s.id = m.subject_id"""
        ).fetchall()

    best = None
    best_score = 0
    for r in rows:
        haystack = _tokenize(f"{r['title']} {r['summary']} {r['content_markdown']} {r['subject_name']}")
        overlap = len(query_tokens & haystack)
        title_overlap = len(query_tokens & _tokenize(r["title"]))
        score = overlap + title_overlap * 3
        if score > best_score:
            best_score = score
            best = r
    return best, best_score


def solve_doubt(conn, question: str, subject_id=None, history=None) -> dict:
    history = history or []
    q_lower = question.lower().strip()
    q_tokens = _tokenize(question)

    # 1. Search platform materials for RAG grounding
    matched_mat, mat_score = _search_materials(conn, q_tokens, subject_id)
    context_snippet = ""
    if matched_mat and mat_score >= 2:
        context_snippet = f"Lesson: {matched_mat['title']} ({matched_mat['subject_name']})\n{matched_mat['summary']}\n{matched_mat['content_markdown']}"

    # 2. Try live LLM if API key configured
    if GEMINI_API_KEY:
        live, used_model = _call_gemini(question, context_snippet, history=history)
        if live:
            return {
                "answer": live,
                "topic_tag": matched_mat["title"] if matched_mat else "AI Tutor",
                "engine_source": f"gemini ({used_model})",
                "followups": [
                    "Give me a quick practice question on this",
                    "Explain this with a real-world analogy",
                ],
            }
    if OPENAI_API_KEY:
        live = _call_openai(question, context_snippet, history)
        if live:
            return {
                "answer": live,
                "topic_tag": matched_mat["title"] if matched_mat else "AI Tutor",
                "engine_source": f"openai ({OPENAI_MODEL})",
                "followups": [
                    "Give me a quick practice question on this",
                    "Summarize this in 3 bullet points",
                ],
            }

    # 3. Direct arithmetic check
    if not any(w in q_lower for w in ["explain", "why", "derivative", "eigenvalue", "ohm"]):
        math_res = _try_math_solver(question)
        if math_res:
            return math_res

    # 4. Curated concept KB match
    best_kb = None
    best_kb_score = 0
    for entry in _CONCEPT_KB:
        score = 0
        for kw in entry["keywords"]:
            if kw in q_lower:
                score += 4 if " " in kw else 2
        if score > best_kb_score:
            best_kb_score = score
            best_kb = entry

    if best_kb and best_kb_score >= 2:
        answer = best_kb["answer"]
        if matched_mat and mat_score >= 3:
            answer += (
                f"\n\n---\n**Recommended StudyAI Lesson:** *{matched_mat['title']}* "
                f"({matched_mat['subject_name']} · {matched_mat['est_minutes']} min read)"
            )
        return {
            "answer": answer,
            "topic_tag": best_kb["topic"],
            "engine_source": "studyai-local-tutor",
            "followups": best_kb["followups"],
        }

    # 5. Material-grounded RAG response
    if matched_mat and mat_score >= 2:
        try:
            takeaways = json.loads(matched_mat["key_takeaways"] or "[]")
        except Exception:
            takeaways = []
        bullets = "\n".join(f"- {t}" for t in takeaways[:4]) or "- Review the core definitions and examples in the lesson."
        excerpt = matched_mat["content_markdown"].strip()
        if len(excerpt) > 650:
            excerpt = excerpt[:650].rsplit(" ", 1)[0] + "..."
        answer = (
            f"### Insights from **{matched_mat['title']}**\n\n"
            f"*Subject: {matched_mat['subject_name']} · Difficulty: {matched_mat['difficulty']}*\n\n"
            f"{matched_mat['summary']}\n\n"
            f"{excerpt}\n\n"
            f"**Key Takeaways:**\n{bullets}\n\n"
            f"*Tip:* If you'd like a deeper breakdown, ask about a specific formula, term, or problem step!"
        )
        return {
            "answer": answer,
            "topic_tag": matched_mat["subject_name"],
            "engine_source": "studyai-lesson-rag",
            "followups": [
                f"Give me a practice question on {matched_mat['title']}",
                f"Summarize {matched_mat['title']} in simple terms",
            ],
        }

    # 6. Structured Socratic study guide fallback for any open question
    clean_q = question.strip().rstrip("?")
    return {
        "answer": (
            f"### Let's Break Down: *\"{clean_q}\"*\n\n"
            "I'm running in **StudyAI Offline Tutor Mode** (add `OPENAI_API_KEY` or `GEMINI_API_KEY` for live generative AI), "
            "so here's a structured way to tackle this question right away:\n\n"
            "1. **Identify the Core Concept:** Underline the key technical term or unknown variable.\n"
            "2. **Recall Governing Rules:** List the formula, theorem, or definition connected to that term.\n"
            "3. **Work a Small Example:** Test your intuition on the simplest possible input (e.g., `n = 1` or `x = 0`).\n"
            "4. **Verify & Reflect:** Check units, edge cases, and whether the result makes intuitive sense.\n\n"
            "**Try asking me about:** *Binary Search*, *Big-O notation*, *Derivatives*, *Eigenvalues*, "
            "*Quadratic equations*, *Newton's Laws*, *Ohm's Law*, *SQL Joins*, *Python recursion*, "
            "*Photosynthesis*, *Molarity & pH*, *Overfitting in ML*, or any arithmetic expression like `(24 + 16) * 5`!"
        ),
        "topic_tag": "Study Strategy",
        "engine_source": "studyai-socratic-guide",
        "followups": [
            "Explain binary search with code",
            "Explain derivatives and power rule",
            "Explain overfitting vs underfitting in ML",
        ],
    }
