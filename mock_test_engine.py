"""
AI Career Companion - Adaptive Skill & Certification Mock Test Engine
Fetches live technical questions from online knowledge APIs and generates
personalized 10-15 question mock assessments based on candidate resume skills and certifications.
"""

import random
import requests
import html
import re
from typing import List, Dict, Any, Optional

# Comprehensive technical question bank by skill / certification for instant offline/online synthesis
SKILL_QUESTION_REPOSITORY: Dict[str, List[Dict[str, Any]]] = {
    # --- Python Programming ---
    "python": [
        {
            "question": "What is the key difference between 'is' and '==' in Python?",
            "options": {
                "A": "'is' compares values; '==' compares memory identity",
                "B": "'is' checks memory address identity; '==' checks value equality",
                "C": "'is' is used only for primitive types; '==' for objects",
                "D": "'is' and '==' perform identical operations in Python 3"
            },
            "correct": "B",
            "skill": "Python",
            "difficulty": "Easy",
            "explanation": "'is' evaluates whether two variables point to the exact same object in memory (id(a) == id(b)), whereas '==' evaluates whether the values stored within the objects are equal."
        },
        {
            "question": "In Python, how does the Global Interpreter Lock (GIL) affect multithreading in CPython?",
            "options": {
                "A": "It allows multiple native threads to execute Python bytecodes simultaneously across CPU cores",
                "B": "It restricts execution to only one thread at a time for Python bytecode, impacting CPU-bound tasks",
                "C": "It prevents threads from performing asynchronous I/O operations",
                "D": "It automatically optimizes recursive functions to iterative calls"
            },
            "correct": "B",
            "skill": "Python",
            "difficulty": "Medium",
            "explanation": "The CPython GIL is a mutex that prevents multiple native threads from executing Python bytecodes at once. For CPU-bound tasks, multiprocessing or C-extensions are used instead of threading."
        },
        {
            "question": "What will be the output of [x for x in range(5) if x % 2 == 0] in Python?",
            "options": {
                "A": "[0, 2, 4]",
                "B": "[2, 4]",
                "C": "[1, 3, 5]",
                "D": "[0, 1, 2, 3, 4]"
            },
            "correct": "A",
            "skill": "Python",
            "difficulty": "Easy",
            "explanation": "range(5) yields integers 0, 1, 2, 3, 4. The condition x % 2 == 0 filters out odd numbers, returning list [0, 2, 4]."
        },
        {
            "question": "Which built-in Python keyword is used to create a generator object that produces values lazily on demand?",
            "options": {
                "A": "return",
                "B": "yield",
                "C": "async def",
                "D": "lambda"
            },
            "correct": "B",
            "skill": "Python",
            "difficulty": "Easy",
            "explanation": "'yield' suspends the function execution and sends a value back to the caller, maintaining enough state to resume where it left off."
        },
        {
            "question": "In Python's math module, what are the outputs of math.ceil(-1.03) and math.floor(-1.03)?",
            "options": {
                "A": "-2 and -1",
                "B": "-1 and -2",
                "C": "-1.0 and -1.0",
                "D": "1 and 2"
            },
            "correct": "B",
            "skill": "Python",
            "difficulty": "Medium",
            "tutorial_video_id": "py_std_library",
            "explanation": "math.ceil(x) returns the smallest integer >= x (-1 is greater than -1.03), while math.floor(x) returns the largest integer <= x (-2 is smaller than -1.03)."
        },
        {
            "question": "In Python nested if statements, when the outer if condition evaluates to False, what happens to the inner if condition?",
            "options": {
                "A": "The inner if condition is still evaluated before jumping to outer else",
                "B": "Python skips the entire outer if body including the inner if, and jumps directly to the outer else",
                "C": "Python raises an IndentationError",
                "D": "Both inner else and outer else execute"
            },
            "correct": "B",
            "skill": "Python",
            "difficulty": "Easy",
            "tutorial_video_id": "py_nested_if",
            "explanation": "If the outer if condition is False, Python skips its entire indented block (the inner if is never evaluated) and executes the outer else branch if present."
        },
        {
            "question": "What happens if you write `i++` inside a Python while loop to increment the loop counter?",
            "options": {
                "A": "It increments i by 1 just like in C/Java",
                "B": "It raises a SyntaxError because Python does not support ++ and requires i += 1",
                "C": "It resets i to 0",
                "D": "It converts i to a float"
            },
            "correct": "B",
            "skill": "Python",
            "difficulty": "Easy",
            "tutorial_video_id": "py_while_loop",
            "explanation": "Unlike C, C++, and Java, Python does not have ++ or -- increment/decrement operators; you must use i += 1 or i = i + 1."
        },
        {
            "question": "Given s = 'hello' (indices 0..4), what is the behavior of s[5] versus slicing s[4:8] in Python?",
            "options": {
                "A": "Both raise IndexError",
                "B": "s[5] returns '' and s[4:8] raises IndexError",
                "C": "s[5] raises IndexError, whereas s[4:8] safely returns 'o' without error",
                "D": "Both return 'o'"
            },
            "correct": "C",
            "skill": "Python",
            "difficulty": "Medium",
            "tutorial_video_id": "py_string_slicing",
            "explanation": "Single-character indexing (s[5]) raises IndexError when out of bounds, while slicing (s[4:8]) clamps gracefully to the string boundaries and returns 'o'."
        },
        {
            "question": "What is the key difference between str.find(sub) and str.index(sub), and between str.split(sep) and str.partition(sep) in Python?",
            "options": {
                "A": "find() returns -1 when missing while index() raises ValueError; split() returns a list omitting sep while partition() returns a 3-tuple keeping sep",
                "B": "find() raises ValueError while index() returns -1; both split() and partition() return lists",
                "C": "split() returns a 3-tuple while partition() returns a list",
                "D": "find() and index() are identical in all cases"
            },
            "correct": "A",
            "skill": "Python",
            "difficulty": "Medium",
            "tutorial_video_id": "py_string_functions",
            "explanation": "find() returns -1 if the substring is missing whereas index() raises ValueError. split() returns a list excluding separators, whereas partition() always returns a 3-element tuple (before, sep, after)."
        },
        {
            "question": "In Python, what is the value of `result` after executing `nums = [3, 1, 2]; result = nums.sort()` vs `result = nums.append(4)`?",
            "options": {
                "A": "[1, 2, 3] and [3, 1, 2, 4]",
                "B": "None in both cases, because sort() and append() mutate the list in-place",
                "C": "A sorted copy and a new list",
                "D": "TypeError"
            },
            "correct": "B",
            "skill": "Python",
            "difficulty": "Medium",
            "tutorial_video_id": "py_list_functions",
            "explanation": "Both list.sort() and list.append() modify the list in-place and return None. Use sorted(nums) if you need a new sorted list returned."
        },
        {
            "question": "What happens when you call `t.sort()` vs `sorted(t)` on a Python tuple `t = (3, 1, 2)`?",
            "options": {
                "A": "t.sort() sorts t in-place; sorted(t) returns a tuple",
                "B": "t.sort() raises AttributeError because tuples are immutable; sorted(t) returns a new sorted list",
                "C": "Both return a new tuple",
                "D": "sorted(t) modifies t in-place"
            },
            "correct": "B",
            "skill": "Python",
            "difficulty": "Easy",
            "tutorial_video_id": "py_tuple_functions",
            "explanation": "Tuples are immutable and have no .sort() method (AttributeError). Calling sorted(t) returns a new sorted list, which must be wrapped with tuple(...) if a tuple is needed."
        }
    ],

    # --- C Programming ---
    "c": [
        {
            "question": "In C programming, why is `if (n1 > n2) { ... } else (n1 < n2) { ... }` invalid?",
            "options": {
                "A": "Keywords in C must be capitalized as IF and ELSE",
                "B": "An `else` branch cannot take a conditional expression; only `if` or `else if` accepts a condition",
                "C": "C requires braces only for else, not for if",
                "D": "Relational operators cannot be used inside if statements"
            },
            "correct": "B",
            "skill": "C Programming",
            "difficulty": "Easy",
            "tutorial_video_id": "c_if_else",
            "explanation": "In C, `else` handles the fallback when the `if` condition is false and cannot have a `(condition)` attached to it without `if` (`else if`). Also C keywords must be lowercase."
        },
        {
            "question": "Which mistake commonly causes `if (n / 2 == 0)` or `if (n % 2 = 0)` to fail when checking whether an integer `n` is even in C?",
            "options": {
                "A": "Using `/` (quotient) instead of `%` (modulus remainder), or using `=` (assignment) instead of `==` (equality comparison)",
                "B": "Forgetting to include stdio.h for arithmetic operators",
                "C": "Using int instead of float for even/odd checks",
                "D": "Missing a semicolon after if (n % 2 == 0)"
            },
            "correct": "A",
            "skill": "C Programming",
            "difficulty": "Easy",
            "tutorial_video_id": "c_nested_if_else",
            "explanation": "Modulus `%` computes the remainder (`n % 2 == 0`), whereas `/` gives integer division quotient. Also `=` assigns a value while `==` compares equality."
        },
        {
            "question": "In a C `switch` statement, which data types are allowed in `switch(expr)` and what happens if `break;` is omitted from a matching `case`?",
            "options": {
                "A": "Any type including float and strings; execution stops automatically after the matched case",
                "B": "Only int or char types are allowed; omitting `break;` causes fall-through execution into subsequent cases",
                "C": "Only int is allowed; omitting `break;` causes a compilation error",
                "D": "Strings and ranges like `case 1..10:` are supported directly"
            },
            "correct": "B",
            "skill": "C Programming",
            "difficulty": "Medium",
            "tutorial_video_id": "c_switch_case",
            "explanation": "C `switch` expressions must evaluate to `int` or `char` (not floats or range conditions). Without `break;`, control falls through and executes the following cases."
        },
        {
            "question": "Consider `int i = 1; while (i <= 5) { printf(\"%d\", i); i++; }` in C. What is the value of `i` immediately after the loop terminates?",
            "options": {
                "A": "4",
                "B": "5",
                "C": "6",
                "D": "0"
            },
            "correct": "C",
            "skill": "C Programming",
            "difficulty": "Easy",
            "tutorial_video_id": "c_while_loop",
            "explanation": "During the 5th iteration `i` is printed as 5 and then `i++` increments `i` to 6. The condition `6 <= 5` fails, so the loop exits with `i == 6`."
        },
        {
            "question": "In C, if `char ch = 'A';`, what does `printf(\"%d\", ch);` print compared to `printf(\"%c\", ch);`, and why does `while (ch <= 'Z')` work?",
            "options": {
                "A": "%d prints 65 (ASCII code) while %c prints 'A'; character comparisons compare numeric ASCII values",
                "B": "%d causes a runtime crash on char variables",
                "C": "Both %d and %c print 'A'",
                "D": "Character comparisons require strcmp()"
            },
            "correct": "A",
            "skill": "C Programming",
            "difficulty": "Medium",
            "tutorial_video_id": "c_while_ranges",
            "explanation": "In C, `char` stores an ASCII integer ('A' = 65, 'Z' = 90, 'a' = 97). `%c` prints the character glyph while `%d` prints its integer ASCII code."
        },
        {
            "question": "In C, why does `do { ... scanf(\" %c\", &choice); } while (choice != 'n' || choice != 'N');` cause an infinite loop even when the user enters `'n'`?",
            "options": {
                "A": "do-while loops cannot use char variables",
                "B": "Using `||` instead of `&&` makes the condition always true because `'n' != 'N'` is true",
                "C": "The semicolon after `while(...)` terminates the condition early",
                "D": "scanf requires `%s` for a single character"
            },
            "correct": "B",
            "skill": "C Programming",
            "difficulty": "Medium",
            "tutorial_video_id": "c_do_while",
            "explanation": "With `||`, entering `'n'` makes `'n' != 'N'` true, so the overall OR condition remains true forever. It must use `&&` (`choice != 'n' && choice != 'N'`). Also remember the trailing `;` after `while(...);`."
        },
        {
            "question": "In a C prime-number check loop `for (i = 2; i < no; i++) if (no % i == 0) flag = 0; break;`, why does `no = 15` wrongly report as prime when curly braces `{}` are omitted?",
            "options": {
                "A": "Starting at i = 2 skips checking divisor 1",
                "B": "Without `{}`, only `flag = 0;` belongs to `if`; `break;` runs unconditionally on `i = 2` before testing `i = 3`",
                "C": "C uses indentation to group statements inside `if`",
                "D": "The `%` operator only works with even numbers"
            },
            "correct": "B",
            "skill": "C Programming",
            "difficulty": "Medium",
            "tutorial_video_id": "c_prime_number",
            "explanation": "Unlike Python, C ignores indentation for block scoping. Without `{ flag = 0; break; }`, `break;` executes unconditionally on the first iteration (`i = 2`), exiting early with `flag == 1`."
        }
    ],

    # --- Java & OOP ---
    "java": [
        {
            "question": "In Java, what is the fundamental difference between String, StringBuilder, and StringBuffer?",
            "options": {
                "A": "String is mutable; StringBuilder and StringBuffer are immutable",
                "B": "String is immutable; StringBuilder is mutable (non-thread-safe); StringBuffer is mutable and thread-safe (synchronized)",
                "C": "StringBuffer is faster than StringBuilder because it is not synchronized",
                "D": "String cannot be stored in heap memory"
            },
            "correct": "B",
            "skill": "Java",
            "difficulty": "Medium",
            "explanation": "String objects are immutable. StringBuilder is mutable and faster for single-threaded operations. StringBuffer contains synchronized methods making it thread-safe."
        },
        {
            "question": "Which OOP principle ensures that a subclass can substitute its superclass without breaking client code?",
            "options": {
                "A": "Single Responsibility Principle (SRP)",
                "B": "Liskov Substitution Principle (LSP)",
                "C": "Interface Segregation Principle (ISP)",
                "D": "Dependency Inversion Principle (DIP)"
            },
            "correct": "B",
            "skill": "OOP / Java",
            "difficulty": "Medium",
            "explanation": "LSP states that objects of a superclass should be replaceable with objects of its subclasses without altering the correctness of the program."
        },
        {
            "question": "In Java's memory model, where are local primitive variables and method call frames stored versus object instances?",
            "options": {
                "A": "Primitive locals on Stack; Object instances on Heap",
                "B": "Primitive locals on Heap; Object instances on Stack",
                "C": "Both are stored exclusively in Metaspace",
                "D": "Both are stored in PermGen memory"
            },
            "correct": "A",
            "skill": "Java",
            "difficulty": "Medium",
            "explanation": "Local variables inside methods reside on Thread Stack. All object instances and arrays are allocated on the Heap."
        }
    ],

    # --- Data Structures & Algorithms ---
    "dsa": [
        {
            "question": "What is the worst-case time complexity of searching an element in a balanced Red-Black Tree or AVL Tree?",
            "options": {
                "A": "O(1)",
                "B": "O(log N)",
                "C": "O(N)",
                "D": "O(N log N)"
            },
            "correct": "B",
            "skill": "DSA",
            "difficulty": "Easy",
            "explanation": "Balanced binary search trees guarantee that tree height stays bounded by O(log N), ensuring lookup, insertion, and deletion run in worst-case O(log N) time."
        },
        {
            "question": "Which data structure is optimal for implementing an LRU (Least Recently Used) Cache with O(1) get and put operations?",
            "options": {
                "A": "Binary Heap + Array",
                "B": "Doubly Linked List + Hash Map",
                "C": "Singly Linked List + Binary Search Tree",
                "D": "Stack + Queue"
            },
            "correct": "B",
            "skill": "DSA",
            "difficulty": "Medium",
            "explanation": "A Hash Map provides O(1) key lookup to node references, and a Doubly Linked List allows O(1) removal and re-insertion of recently accessed nodes at the head."
        },
        {
            "question": "What is the primary advantage of Kadane's Algorithm for the Maximum Subarray Problem?",
            "options": {
                "A": "Kadane runs in O(N) linear time and O(1) space, while Divide & Conquer runs in O(N log N) time",
                "B": "Kadane works only with positive numbers",
                "C": "Kadane requires O(N) auxiliary memory",
                "D": "Kadane computes all permutations explicitly"
            },
            "correct": "A",
            "skill": "DSA",
            "difficulty": "Medium",
            "explanation": "Kadane's dynamic programming approach solves maximum contiguous subarray sum in a single O(N) pass with O(1) space."
        },
        {
            "question": "In a directed graph, which algorithm determines the topological ordering of vertices and detects cycles in O(V + E) time?",
            "options": {
                "A": "Dijkstra's Algorithm",
                "B": "Kahn's Algorithm (BFS with In-degrees) or DFS with recursion stack tracking",
                "C": "Prim's Algorithm",
                "D": "Floyd-Warshall Algorithm"
            },
            "correct": "B",
            "skill": "DSA",
            "difficulty": "Medium",
            "explanation": "Kahn's algorithm tracks vertex in-degrees. If the number of processed vertices in topological order is less than |V|, a cycle is detected."
        }
    ],

    # --- React & Frontend ---
    "react": [
        {
            "question": "In React, what is the purpose of the useEffect hook's cleanup return function?",
            "options": {
                "A": "To re-render child components when parent state changes",
                "B": "To cancel network subscriptions, timers, or event listeners before unmounting or re-running",
                "C": "To update state directly without triggering a re-render",
                "D": "To force garbage collection of DOM elements"
            },
            "correct": "B",
            "skill": "React",
            "difficulty": "Easy",
            "explanation": "The cleanup function returned inside useEffect runs before unmounting and before subsequent effect executions to prevent memory leaks."
        },
        {
            "question": "What is the Virtual DOM in React and why does it enhance performance?",
            "options": {
                "A": "It is an exact replica of browser memory that replaces HTML",
                "B": "It is a lightweight JavaScript representation of real DOM used for diffing and batching updates",
                "C": "It is a server-side compiler that converts CSS to WebAssembly",
                "D": "It executes code directly in the browser kernel"
            },
            "correct": "B",
            "skill": "React / Web",
            "difficulty": "Medium",
            "explanation": "React maintains an in-memory Virtual DOM. When state changes, it computes the minimal diff between trees and batches updates to the real DOM."
        },
        {
            "question": "Which React hook should you use to memoize an expensive calculated value across renders unless dependencies change?",
            "options": {
                "A": "useCallback",
                "B": "useMemo",
                "C": "useRef",
                "D": "useReducer"
            },
            "correct": "B",
            "skill": "React",
            "difficulty": "Easy",
            "explanation": "useMemo memoizes the result of an expensive calculation, whereas useCallback memoizes the callback function definition itself."
        }
    ],

    # --- JavaScript & TypeScript ---
    "javascript": [
        {
            "question": "What is the output of typeof null and typeof NaN in JavaScript?",
            "options": {
                "A": "'null' and 'nan'",
                "B": "'object' and 'number'",
                "C": "'undefined' and 'number'",
                "D": "'object' and 'undefined'"
            },
            "correct": "B",
            "skill": "JavaScript",
            "difficulty": "Easy",
            "explanation": "In JavaScript, typeof null === 'object' due to early language implementation history. NaN stands for Not-a-Number, but its type is 'number'."
        },
        {
            "question": "In JavaScript Event Loop, how are Microtasks (Promise.then) prioritized against Macrotasks (setTimeout)?",
            "options": {
                "A": "Macrotasks execute before pending microtasks",
                "B": "All microtasks in the microtask queue are drained completely before the next macrotask is processed",
                "C": "Microtasks and macrotasks alternate 1-to-1",
                "D": "Promises run in separate background OS threads"
            },
            "correct": "B",
            "skill": "JavaScript",
            "difficulty": "Medium",
            "explanation": "After each macrotask completes, JavaScript exhausts all jobs in the Microtask queue before picking the next macrotask."
        },
        {
            "question": "What is the key difference between TypeScript interface and type alias?",
            "options": {
                "A": "Interface supports declaration merging; type alias cannot be reopened for declaration merging",
                "B": "Type alias only supports string literals; interface supports objects",
                "C": "Interface compiles directly into runtime JavaScript code",
                "D": "Type aliases cannot define union types"
            },
            "correct": "A",
            "skill": "TypeScript",
            "difficulty": "Medium",
            "explanation": "TypeScript interfaces support declaration merging where multiple declarations combine their members. Type aliases cannot be reopened."
        }
    ],

    # --- SQL & Databases ---
    "sql": [
        {
            "question": "What is the difference between INNER JOIN, LEFT JOIN, and FULL OUTER JOIN in SQL?",
            "options": {
                "A": "INNER JOIN returns matching rows in both; LEFT JOIN returns all left rows plus matched right; FULL OUTER returns all rows from both tables",
                "B": "LEFT JOIN filters out NULL values from left table",
                "C": "INNER JOIN returns duplicates while LEFT JOIN removes duplicates",
                "D": "FULL OUTER JOIN only works on primary keys"
            },
            "correct": "A",
            "skill": "SQL / Databases",
            "difficulty": "Easy",
            "explanation": "INNER JOIN returns matched records. LEFT JOIN returns all left records and matched right records. FULL OUTER JOIN returns all rows from both tables."
        },
        {
            "question": "In database ACID properties, what does 'Isolation' guarantee?",
            "options": {
                "A": "Data changes are permanently written to disk",
                "B": "Concurrent transactions execute independently without interfering with intermediate state",
                "C": "All operations in a transaction either complete entirely or roll back completely",
                "D": "Data schema conforms strictly to 3NF"
            },
            "correct": "B",
            "skill": "DBMS",
            "difficulty": "Medium",
            "explanation": "Isolation ensures concurrent transactions result in a state that would be obtained if transactions executed sequentially."
        },
        {
            "question": "What data structure is most widely used by default in MySQL InnoDB and PostgreSQL for indexing?",
            "options": {
                "A": "Hash Index",
                "B": "B+ Tree Index",
                "C": "R-Tree Spatial Index",
                "D": "Inverted Full-Text Index"
            },
            "correct": "B",
            "skill": "Databases",
            "difficulty": "Medium",
            "explanation": "B+ Trees store records at leaf nodes linked sequentially, optimizing both point lookups and range scans."
        }
    ],

    # --- Cloud & DevOps ---
    "cloud": [
        {
            "question": "In Docker containerization, what is the fundamental difference between an Image and a Container?",
            "options": {
                "A": "An image is a running process; a container is a read-only template",
                "B": "An image is an immutable read-only template; a container is a running instance with a writable layer",
                "C": "A container includes a full guest OS kernel; an image does not",
                "D": "Docker images only run on Linux servers"
            },
            "correct": "B",
            "skill": "Docker / DevOps",
            "difficulty": "Easy",
            "explanation": "A Docker Image is an immutable snapshot with instructions. A container is a live instance with an added read-write layer."
        },
        {
            "question": "In Kubernetes, which controller ensures that a specified number of identical pod replicas are running at all times?",
            "options": {
                "A": "Ingress Controller",
                "B": "ReplicaSet / Deployment Controller",
                "C": "Kubelet Service Daemon",
                "D": "ConfigMap Manager"
            },
            "correct": "B",
            "skill": "Kubernetes / Cloud",
            "difficulty": "Medium",
            "explanation": "A Deployment manages ReplicaSets, which maintain the desired count of replica Pods running across the cluster."
        },
        {
            "question": "In AWS Cloud Architecture, which storage service provides scalable object storage accessed via HTTP/REST APIs with 99.999999999% (11 9's) durability?",
            "options": {
                "A": "Amazon EBS",
                "B": "Amazon S3",
                "C": "Amazon EFS",
                "D": "Amazon RDS"
            },
            "correct": "B",
            "skill": "AWS / Cloud",
            "difficulty": "Easy",
            "explanation": "Amazon S3 is an object storage service designed to store and protect data with 11 9's durability."
        },
        {
            "question": "In CI/CD automation, what is the distinction between Continuous Delivery and Continuous Deployment?",
            "options": {
                "A": "Continuous Delivery requires manual approval before releasing to production; Continuous Deployment automates release without human intervention",
                "B": "Continuous Delivery runs unit tests; Continuous Deployment does not",
                "C": "Continuous Deployment applies only to mobile apps",
                "D": "Continuous Delivery requires Docker; Continuous Deployment requires Kubernetes"
            },
            "correct": "A",
            "skill": "CI/CD / DevOps",
            "difficulty": "Medium",
            "explanation": "In Continuous Delivery, code changes are automatically tested and staged for manual 1-click release. In Continuous Deployment, validated changes deploy to production automatically."
        }
    ],

    # --- AI, Machine Learning & Data Science ---
    "ai_ml": [
        {
            "question": "In Machine Learning classification, what does the ROC-AUC score measure?",
            "options": {
                "A": "The training loss curve convergence speed",
                "B": "The model's ability to distinguish between positive and negative classes across all decision thresholds",
                "C": "The exact mean squared error between predictions and target labels",
                "D": "The percentage of outliers in the dataset"
            },
            "correct": "B",
            "skill": "Machine Learning",
            "difficulty": "Medium",
            "explanation": "ROC-AUC evaluates how well the classifier ranks positive instances higher than negative instances across all decision thresholds."
        },
        {
            "question": "What is the primary purpose of the Self-Attention mechanism in Transformer architectures?",
            "options": {
                "A": "To compress image resolutions in convolutional layers",
                "B": "To dynamically weight contextual relationships of each token with every other token in the sequence in parallel",
                "C": "To replace backpropagation with genetic algorithms",
                "D": "To enforce strict sequential token processing"
            },
            "correct": "B",
            "skill": "Deep Learning / NLP",
            "difficulty": "Hard",
            "explanation": "Self-attention computes Query-Key-Value interactions, allowing the model to attend to relevant tokens across the entire context window in parallel."
        },
        {
            "question": "What technique is commonly used to prevent overfitting in Deep Neural Networks by randomly deactivating neuron activations during training?",
            "options": {
                "A": "Batch Normalization",
                "B": "Dropout Regularization",
                "C": "Gradient Clipping",
                "D": "Learning Rate Decay"
            },
            "correct": "B",
            "skill": "Deep Learning",
            "difficulty": "Easy",
            "explanation": "Dropout randomly deactivates a fraction of neurons during training, preventing co-adaptation of features."
        }
    ],

    # --- Certifications (AWS Certified, Azure, Meta, Python Institute) ---
    "certifications": [
        {
            "question": "[AWS Certified Solutions Architect] Which AWS service should be used to decouple components of a distributed microservices architecture asynchronously?",
            "options": {
                "A": "AWS Direct Connect",
                "B": "Amazon SQS (Simple Queue Service) or Amazon SNS",
                "C": "Amazon Route 53",
                "D": "AWS IAM"
            },
            "correct": "B",
            "skill": "AWS Certification",
            "difficulty": "Medium",
            "explanation": "Amazon SQS provides secure, scalable message queuing that decouples microservice components, enabling asynchronous communication."
        },
        {
            "question": "[Azure Fundamentals / Developer] In Microsoft Azure, what provides serverless event-driven compute without provisioning virtual machines?",
            "options": {
                "A": "Azure Virtual Machines (IaaS)",
                "B": "Azure Functions",
                "C": "Azure ExpressRoute",
                "D": "Azure Blob Storage"
            },
            "correct": "B",
            "skill": "Azure Certification",
            "difficulty": "Easy",
            "explanation": "Azure Functions is an event-driven serverless compute service that executes code in response to HTTP requests, queues, or timers."
        },
        {
            "question": "[Python Institute / PCAP Certified] What exception is raised in Python when attempting to access a dictionary key that does not exist?",
            "options": {
                "A": "IndexError",
                "B": "KeyError",
                "C": "ValueError",
                "D": "AttributeError"
            },
            "correct": "B",
            "skill": "Python Certification",
            "difficulty": "Easy",
            "explanation": "Accessing a missing key via dict[key] raises KeyError. Using dict.get(key) returns None or a default value instead."
        }
    ]
}


def fetch_online_opentdb_questions(count: int = 5) -> List[Dict[str, Any]]:
    """
    Fetches live verified computer science questions from Open Trivia DB / Online API.
    Category 18 = Science: Computers
    """
    url = f"https://opentdb.com/api.php?amount={count}&category=18&type=multiple"
    online_questions = []

    try:
        resp = requests.get(url, timeout=3.5)
        if resp.status_code == 200:
            data = resp.json()
            if data.get("response_code") == 0 and "results" in data:
                for idx, item in enumerate(data["results"]):
                    q_text = html.unescape(item.get("question", ""))
                    correct_ans = html.unescape(item.get("correct_answer", ""))
                    incorrect_answers = [html.unescape(ans) for ans in item.get("incorrect_answers", [])]

                    # Shuffle and map to A, B, C, D
                    all_options = incorrect_answers + [correct_ans]
                    random.shuffle(all_options)

                    correct_letter = "A"
                    options_dict = {}
                    letters = ["A", "B", "C", "D"]
                    for i, opt in enumerate(all_options[:4]):
                        letter = letters[i]
                        options_dict[letter] = opt
                        if opt == correct_ans:
                            correct_letter = letter

                    diff = item.get("difficulty", "medium").title()
                    online_questions.append({
                        "question": q_text,
                        "options": options_dict,
                        "correct": correct_letter,
                        "skill": "Computer Science & IT (Live Web)",
                        "difficulty": diff,
                        "explanation": f"The correct answer is '{correct_ans}'. This question was fetched live from online technical assessment repositories."
                    })
    except Exception as e:
        print(f"[Online Tech Questions Fetch Note]: {e}")

    return online_questions


def generate_tailored_mock_test(
    skills: Optional[List[str]] = None,
    certifications: Optional[List[str]] = None,
    target_role: Optional[str] = None,
    difficulty: str = "all",
    count: int = 12
) -> List[Dict[str, Any]]:
    """
    Generates an adaptive, skill-tailored 10-15 question technical mock test.
    Combines candidate resume skills, certifications, online tech questions, and core CS assessment pools.
    """
    # Enforce 10-15 questions requirement
    count = max(10, min(15, int(count or 12)))

    skills = [s.strip().lower() for s in (skills or []) if s.strip()]
    certifications = [c.strip().lower() for c in (certifications or []) if c.strip()]
    target_role = (target_role or "Software Engineer").lower()

    selected_pool: List[Dict[str, Any]] = []

    # Map candidate skills to question categories
    skill_category_map = {
        "python": "python",
        "django": "python",
        "flask": "python",
        "fastapi": "python",
        "c": "c",
        "c programming": "c",
        "c language": "c",
        "embedded c": "c",
        "java": "java",
        "spring": "java",
        "spring boot": "java",
        "dsa": "dsa",
        "data structures": "dsa",
        "algorithms": "dsa",
        "c++": "dsa",
        "react": "react",
        "react.js": "react",
        "next.js": "react",
        "javascript": "javascript",
        "typescript": "javascript",
        "node.js": "javascript",
        "sql": "sql",
        "mysql": "sql",
        "postgresql": "sql",
        "dbms": "sql",
        "aws": "cloud",
        "docker": "cloud",
        "kubernetes": "cloud",
        "ci/cd": "cloud",
        "azure": "cloud",
        "machine learning": "ai_ml",
        "deep learning": "ai_ml",
        "ai": "ai_ml",
        "data science": "ai_ml"
    }

    matched_categories = set()
    for s in skills:
        for key, cat in skill_category_map.items():
            if len(key) <= 2:
                # Strict token matching for short keys like 'c' and 'ai' (never match 'c' inside 'c++' or 'react')
                if key == "c" and ("c++" in s or "c#" in s):
                    continue
                if re.search(r'(?<![a-z0-9\+\#])' + re.escape(key) + r'(?![a-z0-9\+\#])', s):
                    matched_categories.add(cat)
            elif key in s:
                matched_categories.add(cat)

    if certifications or "certified" in target_role or "aws" in " ".join(skills):
        matched_categories.add("certifications")

    # If no specific category matched, default to balanced core tech set
    if not matched_categories:
        matched_categories = {"dsa", "python", "javascript", "sql", "cloud"}

    # 1. Gather skill-tailored questions strictly from matched categories
    for cat in matched_categories:
        if cat in SKILL_QUESTION_REPOSITORY:
            selected_pool.extend(SKILL_QUESTION_REPOSITORY[cat])

    # 2. Only supplement if pool is smaller than requested question count
    if len(selected_pool) < count:
        needed = count - len(selected_pool)
        online_qs = fetch_online_opentdb_questions(count=min(needed, 5))
        selected_pool.extend(online_qs)

    # 3. If still below required count, supplement with foundational CS pool
    if len(selected_pool) < count:
        for cat in ["dsa", "sql", "python"]:
            if cat not in matched_categories and cat in SKILL_QUESTION_REPOSITORY:
                selected_pool.extend(SKILL_QUESTION_REPOSITORY[cat])
            if len(selected_pool) >= count:
                break

    # 4. Filter by difficulty if requested
    if difficulty.lower() in ["easy", "medium", "hard"]:
        filtered = [q for q in selected_pool if q.get("difficulty", "").lower() == difficulty.lower()]
        if len(filtered) >= count:
            selected_pool = filtered

    # Shuffle and pick exactly count questions
    random.shuffle(selected_pool)
    final_questions = selected_pool[:count]

    # Format output with unique IDs and standard structure
    formatted_output = []
    for idx, q in enumerate(final_questions, 1):
        item = {
            "id": idx,
            "question": q["question"],
            "options": q["options"],
            "correct_option": q["correct"],
            "skill_tag": q.get("skill", "General Tech"),
            "difficulty": q.get("difficulty", "Medium"),
            "explanation": q.get("explanation", "The selected option correctly applies core technical principles.")
        }
        if q.get("tutorial_video_id"):
            item["tutorial_video_id"] = q["tutorial_video_id"]
        formatted_output.append(item)

    return formatted_output


def get_learn_anything_url(skill_name: str) -> str:
    """
    Returns direct interactive learning roadmap URL from learn-anything.xyz for the given skill.
    Used in post-test evaluation and single-page executive reports.
    """
    slug_map = {
        'python': 'https://learn-anything.xyz/python',
        'java': 'https://learn-anything.xyz/java',
        'c++': 'https://learn-anything.xyz/c-plus-plus',
        'c#': 'https://learn-anything.xyz/csharp',
        '.net': 'https://learn-anything.xyz/csharp',
        'javascript': 'https://learn-anything.xyz/javascript',
        'typescript': 'https://learn-anything.xyz/typescript',
        'react': 'https://learn-anything.xyz/react',
        'react.js': 'https://learn-anything.xyz/react',
        'node.js': 'https://learn-anything.xyz/nodejs',
        'sql': 'https://learn-anything.xyz/sql',
        'mysql': 'https://learn-anything.xyz/mysql',
        'postgresql': 'https://learn-anything.xyz/postgresql',
        'mongodb': 'https://learn-anything.xyz/mongodb',
        'database': 'https://learn-anything.xyz/databases',
        'dbms': 'https://learn-anything.xyz/databases',
        'dsa': 'https://learn-anything.xyz/data-structures',
        'data structures': 'https://learn-anything.xyz/data-structures',
        'algorithms': 'https://learn-anything.xyz/algorithms',
        'machine learning': 'https://learn-anything.xyz/machine-learning',
        'deep learning': 'https://learn-anything.xyz/deep-learning',
        'data science': 'https://learn-anything.xyz/data-science',
        'software testing': 'https://learn-anything.xyz/software-testing',
        'testing': 'https://learn-anything.xyz/software-testing',
        'android': 'https://learn-anything.xyz/android',
        'kotlin': 'https://learn-anything.xyz/kotlin',
        'docker': 'https://learn-anything.xyz/docker',
        'kubernetes': 'https://learn-anything.xyz/kubernetes',
        'git': 'https://learn-anything.xyz/git',
        'cloud': 'https://learn-anything.xyz/cloud-computing',
        'aws': 'https://learn-anything.xyz/aws',
        'ui/ux': 'https://learn-anything.xyz/ui-design',
        'php': 'https://learn-anything.xyz/php',
        'html': 'https://learn-anything.xyz/html',
        'css': 'https://learn-anything.xyz/css'
    }
    key = str(skill_name or '').lower().strip()
    for k, url in slug_map.items():
        if k == key or k in key or key in k:
            return url
    clean_slug = re.sub(r'[^a-zA-Z0-9]+', '-', key).strip('-')
    return f"https://learn-anything.xyz/{clean_slug}" if clean_slug else "https://learn-anything.xyz/"

