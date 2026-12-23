"""Idempotent rich seed data for StudyAI."""
import json
from datetime import datetime, timedelta, timezone
from .auth import hash_password
from .database import today_iso, utc_now_iso


def _days_ago_iso(days: int) -> str:
    return (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")


SUBJECTS = [
    {
        "name": "Mathematics",
        "slug": "mathematics",
        "description": "Calculus, linear algebra, probability, and problem-solving foundations.",
        "icon": "sigma",
        "color": "#6366f1",
        "difficulty": "Intermediate",
    },
    {
        "name": "Data Structures & Algorithms",
        "slug": "dsa",
        "description": "Big-O analysis, searching, sorting, trees, graphs, and dynamic programming.",
        "icon": "git-branch",
        "color": "#8b5cf6",
        "difficulty": "Intermediate",
    },
    {
        "name": "Computer Science & Python",
        "slug": "python-cs",
        "description": "Modern Python, OOP, relational SQL databases, and software engineering basics.",
        "icon": "code",
        "color": "#06b6d4",
        "difficulty": "Beginner",
    },
    {
        "name": "Physics",
        "slug": "physics",
        "description": "Classical mechanics, Newton's laws, energy conservation, and electric circuits.",
        "icon": "atom",
        "color": "#f59e0b",
        "difficulty": "Intermediate",
    },
    {
        "name": "AI & Machine Learning",
        "slug": "ai-ml",
        "description": "Supervised learning, gradient descent, bias-variance, and evaluation metrics.",
        "icon": "sparkles",
        "color": "#10b981",
        "difficulty": "Advanced",
    },
    {
        "name": "Chemistry & Biology",
        "slug": "chem-bio",
        "description": "Chemical bonding, solutions, pH, photosynthesis, and cellular respiration.",
        "icon": "flask",
        "color": "#f43f5e",
        "difficulty": "Beginner",
    },
]

MATERIALS = {
    "mathematics": [
        {
            "title": "Derivatives & the Power Rule",
            "summary": "Understand instantaneous rate of change, tangent slopes, and fast differentiation rules.",
            "difficulty": "Beginner",
            "est_minutes": 12,
            "resource_url": "https://www.khanacademy.org/math/calculus-1",
            "key_takeaways": [
                "A derivative f'(x) represents the instantaneous slope of f(x) at x.",
                "Power rule: d/dx(x^n) = n * x^(n-1) for any real exponent n.",
                "The derivative of any constant is always 0.",
                "Differentiation is linear: (af + bg)' = a*f' + b*g'.",
            ],
            "content_markdown": """### Why Derivatives Matter
Think of speed on a road trip: **average speed** compares total distance over total time, while your **speedometer** shows the **instantaneous rate of change** — that is a derivative.

### Core Differentiation Rules
- **Constant Rule:** `d/dx(c) = 0`
- **Power Rule:** `d/dx(xⁿ) = n·xⁿ⁻¹`
- **Sum / Difference Rule:** `(f ± g)' = f' ± g'`
- **Constant Multiple:** `(c·f)' = c·f'`

### Worked Example
Find the derivative of `f(x) = 4x³ - 7x² + 5x - 9`:
1. `d/dx(4x³) = 12x²`
2. `d/dx(-7x²) = -14x`
3. `d/dx(5x) = 5`
4. `d/dx(-9) = 0`

**Answer:** `f'(x) = 12x² - 14x + 5`

### Quick Self-Check
At `x = 1`, the slope of the tangent line is `f'(1) = 12 - 14 + 5 = 3`.""",
        },
        {
            "title": "Chain Rule & Composite Functions",
            "summary": "Differentiate nested functions accurately without missing the inner derivative.",
            "difficulty": "Intermediate",
            "est_minutes": 16,
            "resource_url": "https://www.khanacademy.org/math/ap-calculus-ab",
            "key_takeaways": [
                "Chain rule: d/dx[f(g(x))] = f'(g(x)) · g'(x).",
                "Peel functions from the outside in, keeping the inner expression intact first.",
                "Always multiply by the derivative of the inner function.",
            ],
            "content_markdown": """### The Onion Principle
Composite functions like `h(x) = (3x² + 1)⁵` behave like layers of an onion. Differentiate the **outer layer** while leaving the inside untouched, then multiply by the derivative of the **inner layer**.

### Formula
```
d/dx [ f(g(x)) ] = f'(g(x)) · g'(x)
```

### Step-by-Step Example
Differentiate `h(x) = (3x² + 1)⁵`:
- Outer function: `f(u) = u⁵` → `f'(u) = 5u⁴`
- Inner function: `g(x) = 3x² + 1` → `g'(x) = 6x`
- Multiply together: `h'(x) = 5(3x² + 1)⁴ · 6x = 30x(3x² + 1)⁴`

### Common Mistake
Stopping at `5(3x² + 1)⁴` and forgetting the `· 6x`! Always check if there is an inner expression depending on `x`.""",
        },
        {
            "title": "Eigenvalues, Matrices & Determinants",
            "summary": "Learn how square matrices scale vectors and how to solve the characteristic equation.",
            "difficulty": "Advanced",
            "est_minutes": 20,
            "resource_url": "https://www.3blue1brown.com/topics/linear-algebra",
            "key_takeaways": [
                "Eigenvalues satisfy Av = λv where v is a nonzero eigenvector.",
                "Solve det(A - λI) = 0 to discover all eigenvalues.",
                "The sum of eigenvalues equals the trace (sum of diagonal entries).",
            ],
            "content_markdown": """### Geometric Intuition
Most vectors rotate *and* stretch when multiplied by a matrix `A`. **Eigenvectors** are special directions that stay on their own span — they are only scaled by factor `λ` (the **eigenvalue**).

### Characteristic Equation
```
det(A - λI) = 0
```
For a `2×2` matrix `A = [[a, b], [c, d]]`:
- `trace(A) = a + d = λ₁ + λ₂`
- `det(A) = ad - bc = λ₁ · λ₂`

### Example
Let `A = [[2, 0], [0, 5]]`. Since `A` is diagonal, its eigenvalues sit right on the diagonal: `λ₁ = 2` and `λ₂ = 5`!

### Where It's Used
Principal Component Analysis (PCA), PageRank, quantum mechanics, and computer graphics.""",
        },
    ],
    "dsa": [
        {
            "title": "Big-O Notation & Complexity Analysis",
            "summary": "Analyze algorithm speed and memory growth cleanly as input sizes scale.",
            "difficulty": "Beginner",
            "est_minutes": 10,
            "resource_url": "https://www.bigocheatsheet.com/",
            "key_takeaways": [
                "Big-O measures asymptotic worst-case growth rate, not exact seconds.",
                "Drop constant factors and lower-order terms.",
                "Hash map lookups are O(1) average; binary search is O(log n).",
            ],
            "content_markdown": """### Growth Classes From Fastest to Slowest
1. `O(1)` — Constant: array index lookup, stack push/pop
2. `O(log n)` — Logarithmic: binary search on sorted data
3. `O(n)` — Linear: single pass through a list
4. `O(n log n)` — Linearithmic: merge sort, heap sort
5. `O(n²)` — Quadratic: nested loops comparing pairs

### Simplification Rules
- `5n + 200` simplifies to `O(n)`
- `2n² + 40n + 9` simplifies to `O(n²)`

```python
# O(n) time, O(1) space
def find_max(nums):
    best = nums[0]
    for x in nums:
        if x > best:
            best = x
    return best
```""",
        },
        {
            "title": "Binary Search & Divide-and-Conquer",
            "summary": "Master logarithmic search on sorted arrays and avoid classic off-by-one bugs.",
            "difficulty": "Intermediate",
            "est_minutes": 14,
            "resource_url": "https://visualgo.net/en/sorting",
            "key_takeaways": [
                "Binary search requires the array to be sorted.",
                "Each comparison halves the remaining search window.",
                "Use low = mid + 1 and high = mid - 1 to guarantee termination.",
            ],
            "content_markdown": """### Cutting the Problem in Half
Searching a phone book of 1,000,000 names linearly could take 1,000,000 checks. **Binary Search** needs at most **20** checks because `2²⁰ > 1,000,000`!

### Clean Python Template
```python
def binary_search(arr, target):
    low, high = 0, len(arr) - 1
    while low <= high:
        mid = low + (high - low) // 2
        if arr[mid] == target:
            return mid
        if arr[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1
```

### Complexity
- **Time:** `O(log n)`
- **Space:** `O(1)` iterative

### Beyond Arrays
Binary Search also works on *answer spaces* (e.g., finding the minimum capacity needed to ship packages within `D` days).""",
        },
        {
            "title": "Trees, BFS & DFS Traversals",
            "summary": "Compare Queue-based Breadth-First Search with Stack/Recursive Depth-First Search.",
            "difficulty": "Advanced",
            "est_minutes": 18,
            "resource_url": "https://visualgo.net/en/dfsbfs",
            "key_takeaways": [
                "BFS uses a Queue and finds shortest paths in unweighted graphs.",
                "DFS uses a Stack or recursion to explore as deep as possible first.",
                "Inorder traversal of a BST outputs values in sorted order.",
            ],
            "content_markdown": """### Two Fundamental Graph Traversals
- **Breadth-First Search (BFS):** Visits nodes level by level using a **Queue** (`collections.deque`). Ideal for shortest unweighted path.
- **Depth-First Search (DFS):** Explores one branch deeply before backtracking using a **Stack** or recursion. Ideal for cycle detection and topological sorting.

```python
from collections import deque

def bfs(graph, start):
    visited, q = {start}, deque([start])
    order = []
    while q:
        node = q.popleft()
        order.append(node)
        for nxt in graph[node]:
            if nxt not in visited:
                visited.add(nxt)
                q.append(nxt)
    return order
```

Both run in **`O(V + E)`** time!""",
        },
    ],
    "python-cs": [
        {
            "title": "Python Data Structures & Comprehensions",
            "summary": "Choose the right container (list, tuple, set, dict) and write idiomatic Python.",
            "difficulty": "Beginner",
            "est_minutes": 11,
            "resource_url": "https://docs.python.org/3/tutorial/",
            "key_takeaways": [
                "Sets and dicts offer O(1) average membership checks.",
                "Tuples are immutable and safe to use as dict keys.",
                "List comprehensions combine loops and filters concisely.",
            ],
            "content_markdown": """### Picking the Right Container
| Type | Ordered | Mutable | Lookup | Best For |
|---|---|---|---|---|
| `list` | Yes | Yes | `O(n)` | Sequences & stacks |
| `tuple` | Yes | No | `O(n)` | Fixed records & keys |
| `set` | No | Yes | `O(1)` | Unique membership |
| `dict` | Yes | Yes | `O(1)` | Key-value mappings |

### Idiomatic Comprehensions
```python
scores = {"Ada": 95, "Ben": 68, "Cara": 84}
passed = [name for name, s in scores.items() if s >= 70]
# ['Ada', 'Cara']
```""",
        },
        {
            "title": "SQL Joins & Relational Modeling",
            "summary": "Query normalized relational tables cleanly with INNER, LEFT JOIN, and GROUP BY.",
            "difficulty": "Intermediate",
            "est_minutes": 15,
            "resource_url": "https://sqlbolt.com/",
            "key_takeaways": [
                "Primary keys uniquely identify rows; foreign keys link tables.",
                "INNER JOIN returns matches only; LEFT JOIN preserves all left rows.",
                "Use WHERE before grouping and HAVING to filter aggregated groups.",
            ],
            "content_markdown": """### Combining Tables With JOIN
```sql
SELECT s.name, COUNT(a.id) AS attempts, ROUND(AVG(a.score_pct), 1) AS avg_score
FROM users s
LEFT JOIN quiz_attempts a ON a.user_id = s.id
WHERE s.role = 'student'
GROUP BY s.id
HAVING attempts >= 1
ORDER BY avg_score DESC;
```

### Golden Rule
- Filter **individual rows** with `WHERE`.
- Filter **aggregated groups** with `HAVING`.""",
        },
        {
            "title": "Object-Oriented Programming in Python",
            "summary": "Design clean maintainable classes with encapsulation, inheritance, and polymorphism.",
            "difficulty": "Intermediate",
            "est_minutes": 14,
            "resource_url": "https://realpython.com/python3-object-oriented-programming/",
            "key_takeaways": [
                "Classes bundle state (attributes) and behavior (methods).",
                "Prefer composition when modeling 'has-a' relationships.",
                "Special dunder methods like __repr__ improve debugging.",
            ],
            "content_markdown": """### Clean Class Design
```python
class QuizResult:
    def __init__(self, title: str, score: float):
        self.title = title
        self.score = score

    def passed(self, threshold: float = 70.0) -> bool:
        return self.score >= threshold

    def __repr__(self) -> str:
        return f"QuizResult({self.title!r}, {self.score}%)"
```

### The Four Pillars
- **Encapsulation:** Keep invariants inside methods.
- **Abstraction:** Expose simple interfaces over complex internals.
- **Inheritance:** Reuse shared logic cleanly.
- **Polymorphism:** Swap objects sharing the same method signature.""",
        },
    ],
    "physics": [
        {
            "title": "Newton's Laws of Motion",
            "summary": "Master inertia, F = ma, free-body diagrams, and action-reaction pairs.",
            "difficulty": "Beginner",
            "est_minutes": 12,
            "resource_url": "https://www.khanacademy.org/science/physics/forces-newtons-laws",
            "key_takeaways": [
                "Zero net force means constant velocity (which includes rest).",
                "F_net = m * a connects total force to acceleration.",
                "Action-reaction pairs always act on two different objects.",
            ],
            "content_markdown": """### The Three Laws
1. **Inertia:** An object keeps moving at constant velocity unless a net external force acts on it.
2. **Dynamics:** `F_net = m · a` (`1 N = 1 kg·m/s²`).
3. **Action–Reaction:** Forces always come in equal and opposite pairs on *different* bodies.

### Worked Example
A `10 kg` crate experiences `40 N` forward and `15 N` friction backward:
- `F_net = 40 - 15 = 25 N`
- `a = F_net / m = 25 / 10 = 2.5 m/s²`""",
        },
        {
            "title": "Work, Energy & Conservation",
            "summary": "Solve motion problems effortlessly using kinetic energy, potential energy, and work.",
            "difficulty": "Intermediate",
            "est_minutes": 15,
            "resource_url": "https://www.physicsclassroom.com/class/energy",
            "key_takeaways": [
                "Kinetic Energy: KE = (1/2) m v².",
                "Gravitational Potential Energy: PE = m g h.",
                "Without friction, mechanical energy KE + PE stays constant.",
            ],
            "content_markdown": """### Energy Formulas
- **Work:** `W = F · d · cos(θ)` (measured in Joules)
- **Kinetic Energy:** `KE = ½ m v²`
- **Potential Energy:** `PE = m g h` (near Earth, `g ≈ 9.8 m/s²`)

### Free-Fall Shortcut
A `2 kg` ball dropped from `5 m` loses `PE = 2 × 9.8 × 5 = 98 J`. All of it becomes kinetic energy right before impact: `v = √(2gh) ≈ 9.9 m/s`!""",
        },
        {
            "title": "Ohm's Law & Series/Parallel Circuits",
            "summary": "Calculate voltage, current, power, and equivalent resistance confidently.",
            "difficulty": "Intermediate",
            "est_minutes": 13,
            "resource_url": "https://www.khanacademy.org/science/physics/circuits-topic",
            "key_takeaways": [
                "Ohm's Law: V = I · R and Power: P = V · I.",
                "Series resistors add directly: R_eq = R1 + R2.",
                "Parallel resistors always yield R_eq smaller than the smallest branch.",
            ],
            "content_markdown": """### Core Circuit Relationships
- `V = I · R` (Volts = Amps × Ohms)
- `P = V · I = I²R = V²/R` (Watts)

### Equivalent Resistance
- **Series:** `R_eq = R₁ + R₂ + ...` (current is identical everywhere)
- **Parallel:** `1/R_eq = 1/R₁ + 1/R₂ + ...` (voltage is identical across branches)

### Quick Example
Two `12 Ω` resistors in parallel connected to a `12 V` battery:
- `R_eq = 6 Ω`
- Total current `I = 12 V / 6 Ω = 2 A`""",
        },
    ],
    "ai-ml": [
        {
            "title": "Supervised vs. Unsupervised Learning",
            "summary": "Distinguish regression, classification, and clustering with practical examples.",
            "difficulty": "Beginner",
            "est_minutes": 10,
            "resource_url": "https://developers.google.com/machine-learning/crash-course",
            "key_takeaways": [
                "Supervised learning trains on labeled (input, output) pairs.",
                "Regression predicts continuous values; classification predicts categories.",
                "Unsupervised learning discovers hidden structure like clusters.",
            ],
            "content_markdown": """### The ML Taxonomy
- **Supervised Learning (Labeled Data):**
  - *Regression:* House price prediction, temperature forecasting
  - *Classification:* Spam detection, medical diagnosis
- **Unsupervised Learning (Unlabeled Data):**
  - *Clustering:* Customer segmentation (K-Means)
  - *Dimensionality Reduction:* PCA visualization
- **Reinforcement Learning:** Agents learn via rewards (robotics, game AI).""",
        },
        {
            "title": "Bias-Variance Tradeoff & Overfitting",
            "summary": "Diagnose underfitting vs. overfitting and apply regularization effectively.",
            "difficulty": "Intermediate",
            "est_minutes": 15,
            "resource_url": "https://scikit-learn.org/stable/",
            "key_takeaways": [
                "Underfitting (high bias) fails on both train and test sets.",
                "Overfitting (high variance) memorizes train noise and hurts test score.",
                "Regularization (L1/L2), dropout, and more data reduce overfitting.",
            ],
            "content_markdown": """### Reading Train vs. Validation Curves
| Symptom | Diagnosis | Remedy |
|---|---|---|
| Low train, low val | Underfitting (High Bias) | Richer features, deeper model |
| High train, low val | Overfitting (High Variance) | Regularization, more data, pruning |
| High train, high val | Well-generalized | Ready to test! |

### Always Split Your Data
Keep a strict **Train / Validation / Test** split so you never tune hyperparameters against your final exam set.""",
        },
        {
            "title": "Gradient Descent & Loss Functions",
            "summary": "Understand how neural networks and regression models iteratively minimize error.",
            "difficulty": "Advanced",
            "est_minutes": 18,
            "resource_url": "https://www.3blue1brown.com/topics/neural-networks",
            "key_takeaways": [
                "Gradient descent steps opposite the gradient to decrease loss.",
                "Learning rate α controls step size — too big diverges, too small crawls.",
                "MSE suits regression; Cross-Entropy suits classification.",
            ],
            "content_markdown": """### Rolling Down the Loss Valley
Update rule:
```
θ_new = θ_old - α · ∇J(θ_old)
```
Where `α` is the **learning rate** and `∇J(θ)` points in the direction of steepest *increase*.

### Common Variants
- **Batch GD:** Uses full dataset each step (smooth, slower).
- **SGD:** One sample per step (noisy, fast).
- **Mini-Batch + Adam:** Standard modern default in deep learning.""",
        },
    ],
    "chem-bio": [
        {
            "title": "Chemical Bonding: Ionic vs. Covalent",
            "summary": "Predict bond types using electronegativity and electron sharing behavior.",
            "difficulty": "Beginner",
            "est_minutes": 10,
            "resource_url": "https://www.khanacademy.org/science/chemistry",
            "key_takeaways": [
                "Ionic bonds transfer electrons (usually metal + nonmetal).",
                "Covalent bonds share electrons between nonmetals.",
                "Hydrogen bonding gives water its high boiling point.",
            ],
            "content_markdown": """### Comparing Chemical Bonds
- **Ionic (`NaCl`):** Complete transfer of electrons creates oppositely charged ions held by electrostatic attraction.
- **Nonpolar Covalent (`O₂`, `CH₄`):** Electrons shared equally.
- **Polar Covalent (`H₂O`):** Electrons shared unequally, forming partial charges (`δ⁺`, `δ⁻`).""",
        },
        {
            "title": "Molarity, Solutions & the pH Scale",
            "summary": "Calculate concentrations, dilutions, and acidity using logarithmic pH math.",
            "difficulty": "Intermediate",
            "est_minutes": 12,
            "resource_url": "https://www.khanacademy.org/science/ap-chemistry-beta",
            "key_takeaways": [
                "Molarity M = moles of solute / liters of solution.",
                "Dilution formula: M1 * V1 = M2 * V2.",
                "pH = -log10([H+]); every 1-unit drop means 10x more acidic.",
            ],
            "content_markdown": """### Solution Formulas
- **Molarity:** `M = n / V` (mol/L)
- **Dilution:** `M₁V₁ = M₂V₂`
- **Acidity:** `pH = -log₁₀[H⁺]`

Because pH is logarithmic, a solution at `pH = 3` is **100× more acidic** than one at `pH = 5`!""",
        },
        {
            "title": "Photosynthesis & Cellular Respiration",
            "summary": "Trace how chloroplasts capture sunlight and mitochondria convert glucose to ATP.",
            "difficulty": "Beginner",
            "est_minutes": 13,
            "resource_url": "https://www.khanacademy.org/science/biology",
            "key_takeaways": [
                "Photosynthesis converts light, CO₂, and H₂O into glucose and O₂.",
                "Cellular respiration breaks down glucose to generate ~30–32 ATP.",
                "Chloroplasts run photosynthesis; mitochondria power respiration.",
            ],
            "content_markdown": """### Earth's Energy Cycle
**Photosynthesis (Chloroplasts):**
`6CO₂ + 6H₂O + Light → C₆H₁₂O₆ + 6O₂`

**Cellular Respiration (Cytoplasm & Mitochondria):**
`C₆H₁₂O₆ + 6O₂ → 6CO₂ + 6H₂O + ~30–32 ATP`

Notice that the products of one process are the exact reactants of the other!""",
        },
    ],
}

QUIZZES = [
    {
        "subject_slug": "mathematics",
        "title": "Calculus & Linear Algebra Check",
        "description": "Assess your mastery of derivatives, the chain rule, and matrix eigenvalues.",
        "difficulty": "Intermediate",
        "time_limit_mins": 8,
        "passing_score": 70,
        "questions": [
            {
                "prompt": "What is the derivative of f(x) = 4x³ - 7x² + 5?",
                "options": ["12x² - 14x", "12x³ - 14x + 5", "4x² - 7x", "12x² - 7x"],
                "correct_index": 0,
                "explanation": "Apply the Power Rule: d/dx(4x³)=12x², d/dx(-7x²)=-14x, and d/dx(5)=0.",
                "topic_tag": "Power Rule",
                "difficulty": "Beginner",
            },
            {
                "prompt": "Using the Chain Rule, what is d/dx[(3x + 2)⁴]?",
                "options": ["4(3x + 2)³", "12(3x + 2)³", "3(3x + 2)⁴", "12(3x + 2)⁴"],
                "correct_index": 1,
                "explanation": "Outer derivative 4(3x+2)³ multiplied by inner derivative d/dx(3x+2)=3 gives 12(3x+2)³.",
                "topic_tag": "Chain Rule",
                "difficulty": "Intermediate",
            },
            {
                "prompt": "Which equation is solved to find the eigenvalues λ of a square matrix A?",
                "options": ["det(A + λI) = 0", "det(A - λI) = 0", "trace(A · λ) = 0", "A · Aᵀ = λ"],
                "correct_index": 1,
                "explanation": "Eigenvalues satisfy Av = λv, rearranged to (A - λI)v = 0, requiring det(A - λI) = 0.",
                "topic_tag": "Eigenvalues",
                "difficulty": "Advanced",
            },
            {
                "prompt": "For a quadratic ax² + bx + c = 0, when are there two distinct real roots?",
                "options": ["b² - 4ac < 0", "b² - 4ac = 0", "b² - 4ac > 0", "a + b + c = 0"],
                "correct_index": 2,
                "explanation": "A positive discriminant D = b² - 4ac produces ±√D, giving two distinct real roots.",
                "topic_tag": "Quadratics",
                "difficulty": "Beginner",
            },
            {
                "prompt": "What are the eigenvalues of the diagonal matrix [[3, 0], [0, -2]]?",
                "options": ["3 and -2", "0 and 1", "1 and -6", "3 and 2"],
                "correct_index": 0,
                "explanation": "For any diagonal (or triangular) matrix, the eigenvalues are the diagonal entries themselves.",
                "topic_tag": "Eigenvalues",
                "difficulty": "Intermediate",
            },
        ],
    },
    {
        "subject_slug": "dsa",
        "title": "Algorithms & Big-O Mastery",
        "description": "Test complexity notation, binary search mechanics, and graph traversal intuition.",
        "difficulty": "Intermediate",
        "time_limit_mins": 8,
        "passing_score": 70,
        "questions": [
            {
                "prompt": "What is the worst-case time complexity of Binary Search on a sorted array of size n?",
                "options": ["O(1)", "O(log n)", "O(n)", "O(n log n)"],
                "correct_index": 1,
                "explanation": "Binary search halves the remaining search space on every step, giving O(log n).",
                "topic_tag": "Binary Search",
                "difficulty": "Beginner",
            },
            {
                "prompt": "Which data structure is used internally by Breadth-First Search (BFS)?",
                "options": ["Stack", "Queue", "Binary Heap", "Hash Set only"],
                "correct_index": 1,
                "explanation": "BFS explores vertices level by level in FIFO order using a Queue.",
                "topic_tag": "Graph Traversal",
                "difficulty": "Beginner",
            },
            {
                "prompt": "Which Big-O expression correctly simplifies 4n² + 120n + 500?",
                "options": ["O(n)", "O(n log n)", "O(n²)", "O(4n²)"],
                "correct_index": 2,
                "explanation": "Drop lower-order terms and constant multipliers, leaving the dominant term O(n²).",
                "topic_tag": "Big-O Notation",
                "difficulty": "Beginner",
            },
            {
                "prompt": "Which traversal of a Binary Search Tree (BST) visits keys in ascending sorted order?",
                "options": ["Preorder", "Inorder", "Postorder", "Level-order"],
                "correct_index": 1,
                "explanation": "Inorder (Left → Node → Right) naturally outputs keys of a BST in sorted order.",
                "topic_tag": "Trees & BST",
                "difficulty": "Intermediate",
            },
            {
                "prompt": "What is the precondition required for Binary Search to work correctly?",
                "options": ["Unique values only", "Even number of elements", "Input array must be sorted", "Values must be positive"],
                "correct_index": 2,
                "explanation": "Discarding half the array only works if elements are ordered monotonically (sorted).",
                "topic_tag": "Binary Search",
                "difficulty": "Beginner",
            },
        ],
    },
    {
        "subject_slug": "python-cs",
        "title": "Python & SQL Fundamentals",
        "description": "Verify your command of Python containers, OOP concepts, and relational SQL queries.",
        "difficulty": "Beginner",
        "time_limit_mins": 7,
        "passing_score": 70,
        "questions": [
            {
                "prompt": "Which Python built-in collection guarantees O(1) average lookup by unique key?",
                "options": ["list", "tuple", "dict", "str"],
                "correct_index": 2,
                "explanation": "Python dictionaries use hash tables providing O(1) average-time lookup.",
                "topic_tag": "Python Data Structures",
                "difficulty": "Beginner",
            },
            {
                "prompt": "Which SQL JOIN keeps ALL rows from the left table even when no match exists on the right?",
                "options": ["INNER JOIN", "LEFT JOIN", "CROSS JOIN", "SELF JOIN"],
                "correct_index": 1,
                "explanation": "LEFT JOIN preserves every left row and fills unmatched right columns with NULL.",
                "topic_tag": "SQL Joins",
                "difficulty": "Beginner",
            },
            {
                "prompt": "Which SQL clause filters rows AFTER aggregation with GROUP BY?",
                "options": ["WHERE", "ORDER BY", "HAVING", "DISTINCT"],
                "correct_index": 2,
                "explanation": "WHERE filters individual rows before grouping; HAVING filters grouped aggregate results.",
                "topic_tag": "SQL Aggregation",
                "difficulty": "Intermediate",
            },
            {
                "prompt": "In Python, which of the following data types is immutable?",
                "options": ["list", "dict", "set", "tuple"],
                "correct_index": 3,
                "explanation": "Tuples cannot be modified after creation, making them immutable and hashable (if elements are).",
                "topic_tag": "Python Data Structures",
                "difficulty": "Beginner",
            },
            {
                "prompt": "What are the two essential parts of any recursive function?",
                "options": ["Loop and counter", "Base case and recursive step", "Class and instance", "Try and except block"],
                "correct_index": 1,
                "explanation": "A base case stops recursion; the recursive step shrinks the problem toward it.",
                "topic_tag": "Recursion",
                "difficulty": "Beginner",
            },
        ],
    },
    {
        "subject_slug": "physics",
        "title": "Mechanics & Circuits Assessment",
        "description": "Practice Newton's laws, energy conservation, and Ohm's law calculations.",
        "difficulty": "Intermediate",
        "time_limit_mins": 8,
        "passing_score": 70,
        "questions": [
            {
                "prompt": "A 5 kg object accelerates at 4 m/s². What net force acts on it?",
                "options": ["1.25 N", "9 N", "20 N", "40 N"],
                "correct_index": 2,
                "explanation": "By Newton's Second Law, F = m · a = 5 × 4 = 20 N.",
                "topic_tag": "Newton's Laws",
                "difficulty": "Beginner",
            },
            {
                "prompt": "Two 10 Ω resistors are connected in parallel. What is their equivalent resistance?",
                "options": ["20 Ω", "10 Ω", "5 Ω", "2 Ω"],
                "correct_index": 2,
                "explanation": "1/R_eq = 1/10 + 1/10 = 2/10, so R_eq = 5 Ω.",
                "topic_tag": "Circuits & Ohm's Law",
                "difficulty": "Intermediate",
            },
            {
                "prompt": "What happens to an object's kinetic energy if its speed doubles?",
                "options": ["It halves", "It doubles", "It triples", "It quadruples"],
                "correct_index": 3,
                "explanation": "KE = ½ m v² scales with velocity squared, so (2v)² = 4v².",
                "topic_tag": "Work & Energy",
                "difficulty": "Beginner",
            },
            {
                "prompt": "A 12 V battery drives a 3 Ω resistor. What current flows through the resistor?",
                "options": ["0.25 A", "4 A", "9 A", "36 A"],
                "correct_index": 1,
                "explanation": "By Ohm's Law, I = V / R = 12 / 3 = 4 A.",
                "topic_tag": "Circuits & Ohm's Law",
                "difficulty": "Beginner",
            },
            {
                "prompt": "Why don't Newton's Third Law action–reaction forces cancel each other?",
                "options": ["They act at different times", "One is always larger", "They act on different objects", "Friction cancels one"],
                "correct_index": 2,
                "explanation": "Forces can only cancel when acting on the same body; action-reaction pairs act on two distinct bodies.",
                "topic_tag": "Newton's Laws",
                "difficulty": "Intermediate",
            },
        ],
    },
    {
        "subject_slug": "ai-ml",
        "title": "Machine Learning Core Quiz",
        "description": "Challenge your grasp of supervised learning, bias-variance, and gradient descent.",
        "difficulty": "Advanced",
        "time_limit_mins": 8,
        "passing_score": 70,
        "questions": [
            {
                "prompt": "A model achieves 99% training accuracy but only 62% validation accuracy. What is happening?",
                "options": ["Underfitting", "Overfitting", "Zero variance", "Perfect generalization"],
                "correct_index": 1,
                "explanation": "A huge gap between high training score and low validation score signals overfitting (high variance).",
                "topic_tag": "Overfitting",
                "difficulty": "Beginner",
            },
            {
                "prompt": "Predicting house prices from square footage is an example of:",
                "options": ["Classification", "Clustering", "Regression", "Reinforcement Learning"],
                "correct_index": 2,
                "explanation": "Regression predicts continuous numerical targets.",
                "topic_tag": "ML Taxonomy",
                "difficulty": "Beginner",
            },
            {
                "prompt": "Which technique helps reduce overfitting?",
                "options": ["Removing validation data", "Adding L2 regularization", "Increasing polynomial degree indefinitely", "Training for fewer samples"],
                "correct_index": 1,
                "explanation": "L2 regularization penalizes overly large weights, encouraging smoother, generalizing models.",
                "topic_tag": "Overfitting",
                "difficulty": "Intermediate",
            },
            {
                "prompt": "In gradient descent θ := θ - α∇J(θ), what happens if learning rate α is far too large?",
                "options": ["Always converges instantly", "May overshoot and diverge", "Freezes parameters at zero", "Converts MSE to accuracy"],
                "correct_index": 1,
                "explanation": "Overly large steps bounce across the loss valley and can diverge.",
                "topic_tag": "Gradient Descent",
                "difficulty": "Intermediate",
            },
            {
                "prompt": "Which loss function is standard for multi-class classification?",
                "options": ["Mean Squared Error", "Cross-Entropy Loss", "Manhattan Distance", "R-squared"],
                "correct_index": 1,
                "explanation": "Cross-entropy penalizes wrong confident class probabilities effectively.",
                "topic_tag": "Gradient Descent",
                "difficulty": "Advanced",
            },
        ],
    },
    {
        "subject_slug": "chem-bio",
        "title": "Bonding, pH & Cellular Energy",
        "description": "Quick check across chemical bonds, molarity/pH, and cellular bioenergetics.",
        "difficulty": "Beginner",
        "time_limit_mins": 6,
        "passing_score": 70,
        "questions": [
            {
                "prompt": "Which type of bond involves sharing electrons between nonmetal atoms?",
                "options": ["Ionic bond", "Covalent bond", "Metallic bond", "Nuclear bond"],
                "correct_index": 1,
                "explanation": "Covalent bonds form when atoms share pairs of electrons.",
                "topic_tag": "Chemical Bonding",
                "difficulty": "Beginner",
            },
            {
                "prompt": "A solution with pH = 3 is how many times more acidic than a solution with pH = 5?",
                "options": ["2×", "10×", "20×", "100×"],
                "correct_index": 3,
                "explanation": "pH is base-10 logarithmic: 10^(5-3) = 10² = 100× higher [H+].",
                "topic_tag": "pH & Solutions",
                "difficulty": "Intermediate",
            },
            {
                "prompt": "Which organelle is primarily responsible for photosynthesis?",
                "options": ["Mitochondria", "Ribosome", "Chloroplast", "Nucleus"],
                "correct_index": 2,
                "explanation": "Chloroplasts contain chlorophyll and carry out the light reactions and Calvin cycle.",
                "topic_tag": "Cell Biology",
                "difficulty": "Beginner",
            },
            {
                "prompt": "What is the molarity of 2 moles of NaCl dissolved in 4 liters of solution?",
                "options": ["0.5 M", "2 M", "6 M", "8 M"],
                "correct_index": 0,
                "explanation": "Molarity M = moles / liters = 2 / 4 = 0.5 M.",
                "topic_tag": "pH & Solutions",
                "difficulty": "Beginner",
            },
            {
                "prompt": "Which molecule acts as the main energy currency produced by cellular respiration?",
                "options": ["DNA", "ATP", "CO₂", "H₂O"],
                "correct_index": 1,
                "explanation": "Adenosine triphosphate (ATP) powers most cellular reactions.",
                "topic_tag": "Cell Biology",
                "difficulty": "Beginner",
            },
        ],
    },
]


def seed_database(conn) -> None:
    """Populate StudyAI with initial realistic data only once (idempotent)."""
    existing = conn.execute("SELECT COUNT(*) AS cnt FROM subjects").fetchone()["cnt"]
    if existing > 0:
        return

    now = utc_now_iso()
    today = today_iso()

    # 1. Seed users
    users_seed = [
        ("Alex Rivera", "student@studyai.edu", "Student@123", "student", "Computer Science · Year 2", "Crack DSA interviews & raise Calculus score above 85%", 60, 7, 1240, "#6366f1"),
        ("Dr. Maya Lin", "admin@studyai.edu", "Admin@123", "admin", "Platform Administrator", "Curate high-impact learning tracks", 30, 14, 2400, "#8b5cf6"),
        ("Priya Sharma", "priya@studyai.edu", "Student@123", "student", "Data Science · Year 3", "Master Machine Learning & Linear Algebra", 50, 12, 1890, "#10b981"),
        ("Liam Chen", "liam@studyai.edu", "Student@123", "student", "Physics & CS · Year 1", "Ace Mechanics and Python fundamentals", 45, 5, 980, "#f59e0b"),
        ("Sofia Patel", "sofia@studyai.edu", "Student@123", "student", "Pre-Med · Year 2", "Build strong Chemistry & Biology mastery", 40, 9, 1520, "#f43f5e"),
    ]
    user_ids = {}
    for name, email, pw, role, grade, goal, target, streak, xp, color in users_seed:
        pw_hash, salt = hash_password(pw)
        cur = conn.execute(
            """INSERT INTO users
               (name, email, password_hash, salt, role, grade_level, learning_goal,
                daily_target_mins, streak_days, xp_points, last_active_date, avatar_color, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (name, email, pw_hash, salt, role, grade, goal, target, streak, xp, today, color, _days_ago_iso(20)),
        )
        user_ids[email] = cur.lastrowid

    # 2. Seed subjects & materials
    subj_ids = {}
    material_ids = {}
    for s in SUBJECTS:
        cur = conn.execute(
            """INSERT INTO subjects (name, slug, description, icon, color, difficulty, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (s["name"], s["slug"], s["description"], s["icon"], s["color"], s["difficulty"], now),
        )
        sid = cur.lastrowid
        subj_ids[s["slug"]] = sid
        for idx, m in enumerate(MATERIALS[s["slug"]], start=1):
            mcur = conn.execute(
                """INSERT INTO materials
                   (subject_id, title, summary, content_markdown, key_takeaways, difficulty,
                    est_minutes, resource_url, order_index, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    sid,
                    m["title"],
                    m["summary"],
                    m["content_markdown"],
                    json.dumps(m["key_takeaways"]),
                    m["difficulty"],
                    m["est_minutes"],
                    m["resource_url"],
                    idx,
                    now,
                ),
            )
            material_ids[(s["slug"], idx)] = mcur.lastrowid

    # 3. Seed quizzes & questions
    quiz_ids = {}
    quiz_questions = {}
    for q in QUIZZES:
        sid = subj_ids[q["subject_slug"]]
        qcur = conn.execute(
            """INSERT INTO quizzes (subject_id, title, description, difficulty, time_limit_mins, passing_score, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (sid, q["title"], q["description"], q["difficulty"], q["time_limit_mins"], q["passing_score"], now),
        )
        qid = qcur.lastrowid
        quiz_ids[q["subject_slug"]] = qid
        q_list = []
        for item in q["questions"]:
            ic = conn.execute(
                """INSERT INTO questions (quiz_id, prompt, options_json, correct_index, explanation, topic_tag, difficulty, points)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    qid,
                    item["prompt"],
                    json.dumps(item["options"]),
                    item["correct_index"],
                    item["explanation"],
                    item["topic_tag"],
                    item["difficulty"],
                    10,
                ),
            )
            q_list.append({**item, "id": ic.lastrowid})
        quiz_questions[q["subject_slug"]] = q_list

    # 4. Seed realistic student progress & quiz attempts for Alex (demo student)
    alex_id = user_ids["student@studyai.edu"]
    completed_mats = [
        ("python-cs", 1, 1),
        ("python-cs", 2, 0),
        ("dsa", 1, 1),
        ("mathematics", 1, 0),
        ("physics", 1, 0),
        ("chem-bio", 1, 1),
    ]
    for slug, idx, bookmarked in completed_mats:
        mid = material_ids[(slug, idx)]
        conn.execute(
            """INSERT OR IGNORE INTO material_progress (user_id, material_id, completed, bookmarked, completed_at)
               VALUES (?, ?, 1, ?, ?)""",
            (alex_id, mid, bookmarked, _days_ago_iso(idx + 1)),
        )
    # Bookmark one unread lesson
    conn.execute(
        """INSERT OR IGNORE INTO material_progress (user_id, material_id, completed, bookmarked, completed_at)
           VALUES (?, ?, 0, 1, NULL)""",
        (alex_id, material_ids[("dsa", 2)]),
    )

    def _insert_attempt(uid, slug, wrong_indices, days_ago, time_secs):
        qid = quiz_ids[slug]
        qs = quiz_questions[slug]
        answers = []
        correct = 0
        for i, q in enumerate(qs):
            is_ok = i not in wrong_indices
            selected = q["correct_index"] if is_ok else (q["correct_index"] + 1) % 4
            if is_ok:
                correct += 1
            answers.append({
                "question_id": q["id"],
                "prompt": q["prompt"],
                "selected_index": selected,
                "correct_index": q["correct_index"],
                "is_correct": is_ok,
                "topic_tag": q["topic_tag"],
                "explanation": q["explanation"],
                "options": q["options"],
            })
        total = len(qs)
        pct = round((correct / total) * 100, 1)
        passed = 1 if pct >= 70 else 0
        xp = correct * 25 + (50 if passed else 10)
        conn.execute(
            """INSERT INTO quiz_attempts
               (user_id, quiz_id, score_pct, correct_count, total_questions, xp_earned,
                time_taken_secs, passed, answers_json, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (uid, qid, pct, correct, total, xp, time_secs, passed, json.dumps(answers), _days_ago_iso(days_ago)),
        )

    # Alex's history shows upward growth + weak areas in Math (Eigenvalues/Chain Rule) & ML
    _insert_attempt(alex_id, "mathematics", {1, 2, 4}, 9, 340)   # 40% - triggers remediation recs!
    _insert_attempt(alex_id, "python-cs", {2}, 7, 250)           # 80%
    _insert_attempt(alex_id, "dsa", {3}, 5, 305)                 # 80%
    _insert_attempt(alex_id, "physics", {1, 4}, 3, 290)          # 60% - triggers circuits/Newton recs!
    _insert_attempt(alex_id, "python-cs", set(), 2, 210)         # 100% - strong progress curve!
    _insert_attempt(alex_id, "dsa", set(), 1, 235)               # 100%

    # Classmate attempts for admin analytics
    _insert_attempt(user_ids["priya@studyai.edu"], "ai-ml", set(), 3, 260)
    _insert_attempt(user_ids["priya@studyai.edu"], "mathematics", {4}, 2, 310)
    _insert_attempt(user_ids["liam@studyai.edu"], "physics", {4}, 4, 300)
    _insert_attempt(user_ids["sofia@studyai.edu"], "chem-bio", set(), 1, 195)

    # 5. Seed one sample AI Doubt Session for Alex
    scur = conn.execute(
        """INSERT INTO doubt_sessions (user_id, subject_id, title, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?)""",
        (alex_id, subj_ids["dsa"], "Understanding Binary Search", _days_ago_iso(2), _days_ago_iso(2)),
    )
    sess_id = scur.lastrowid
    conn.execute(
        """INSERT INTO doubt_messages (session_id, sender, content, topic_tag, engine_source, followups_json, created_at)
           VALUES (?, 'student', ?, 'Binary Search', '', '[]', ?)""",
        (sess_id, "Why is binary search O(log n) instead of O(n)?", _days_ago_iso(2)),
    )
    conn.execute(
        """INSERT INTO doubt_messages (session_id, sender, content, topic_tag, engine_source, followups_json, helpful, created_at)
           VALUES (?, 'ai', ?, 'Binary Search', 'studyai-local-tutor', ?, 1, ?)""",
        (
            sess_id,
            "### Why Binary Search Is `O(log n)`\n\nOn every comparison, Binary Search eliminates **half** of the remaining elements:\n- Start: `n`\n- Step 1: `n / 2`\n- Step 2: `n / 4`\n- Step `k`: `n / 2ᵏ`\n\nIt stops when `n / 2ᵏ = 1`, which solves to **`k = log₂(n)`**!\n\nFor `1,000,000` sorted items, Linear Search may check all `1,000,000` items, while Binary Search needs at most **20** checks.",
            json.dumps([
                "Show me a dry run of binary search on [2, 5, 8, 12, 16, 23, 38]",
                "How do I write binary search iteratively in Python?",
            ]),
            _days_ago_iso(2),
        ),
    )

    # 6. Seed recent study activity feed for Alex
    activities = [
        ("quiz", "Scored 100% on Algorithms & Big-O Mastery", 175, 1),
        ("quiz", "Scored 100% on Python & SQL Fundamentals", 175, 2),
        ("doubt", "Asked AI Tutor about Binary Search complexity", 15, 2),
        ("material", "Completed lesson: SQL Joins & Relational Modeling", 30, 3),
        ("quiz", "Scored 60% on Mechanics & Circuits Assessment", 60, 3),
        ("material", "Completed lesson: Newton's Laws of Motion", 30, 4),
    ]
    for atype, desc, xp, d_ago in activities:
        conn.execute(
            """INSERT INTO study_activity (user_id, activity_type, description, xp_delta, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            (alex_id, atype, desc, xp, _days_ago_iso(d_ago)),
        )
