"""
Deterministic Seed Catalog for Universal Study Center (Milestone 2).
Provides high-quality, verified educational curricula across diverse disciplines:
- B.Tech (Data Structures, Operating Systems, Machine Learning)
- Programming (Python OOP, Java Collections)
- Mathematics (Probability & Bayes' Theorem)
- Electronics (Digital Logic & Flip-Flops)
- Aptitude (Quantitative Time and Work)
- English (Business Communication & Technical Voice)
- Professional Skills (Relational Databases & SQL Joins)

All content conforms to the 10-step educational framework:
1. What is this?
2. Why does it matter?
3. Progressive Explanations (Beginner / Intermediate / Advanced)
4. Concept Example
5. Visual Learning Diagram/Representation
6. Worked Step-by-Step Example
7. Try It Yourself (with interactive hints)
8. Key Takeaways
9. 3-5 Concept Knowledge Check Questions
10. Mastery Tracking
"""

from typing import List, Dict, Any

SEED_COURSES: List[Dict[str, Any]] = [
    {
        "id": "course-btech-cs",
        "title": "B.Tech Computer Science Core",
        "category": "B.Tech",
        "description": "Essential core engineering disciplines including Data Structures, Operating Systems, and Machine Learning.",
        "icon": "fas fa-microchip",
        "level": "Undergraduate",
        "badge": "Academic Core",
        "order_index": 1,
        "subjects": [
            {
                "id": "subj-dsa",
                "title": "Data Structures & Algorithms",
                "description": "Foundational structures for organizing, storing, and performing high-efficiency operations on data.",
                "icon": "fas fa-network-wired",
                "order_index": 1,
                "modules": [
                    {
                        "id": "mod-trees",
                        "title": "Non-Linear Structures: Trees",
                        "description": "Hierarchical data representation, binary search trees, and tree traversal algorithms.",
                        "order_index": 1,
                        "topics": [
                            {
                                "id": "topic-trees",
                                "slug": "binary-trees-and-traversals",
                                "title": "Binary Trees & Traversals",
                                "summary": "Understand hierarchical node structures, Binary Search Tree properties, and Inorder, Preorder, Postorder traversals.",
                                "est_minutes": 25,
                                "difficulty": "Intermediate",
                                "visual_type": "tree_diagram",
                                "visual_data": """       [10] Root
      /    \\
    [5]    [15]
    / \\      \\
  [2] [7]    [20]
Left Subtree   Right Subtree""",
                                "content": {
                                    "what_is_it": "A Tree is a non-linear hierarchical data structure consisting of nodes connected by directed or undirected edges. A Binary Tree is a specialized tree where each node has at most two children, typically termed the 'left child' and 'right child'.",
                                    "why_it_matters": "Unlike linear arrays or linked lists where search takes O(N) time, balanced Binary Search Trees allow searching, insertion, and deletion in logarithmic O(log N) time. Trees power databases (B-Trees), file systems, DOM trees in browsers, and compiler syntax trees.",
                                    "explanations": {
                                        "beginner": {
                                            "summary": "Think of a tree like a corporate hierarchy or family tree.",
                                            "explanation": "At the very top sits the CEO (the Root node). Below the CEO are department heads (child nodes). Nodes with no one reporting beneath them are leaves. In a Binary Tree, each manager can manage at most two direct reports.",
                                            "analogy": "A decision tree in a 20-questions game: each question branches into Yes (Left) or No (Right) until you reach an answer (Leaf node).",
                                            "example_code_or_text": "# Basic Node representation in Python\nclass TreeNode:\n    def __init__(self, val=0):\n        self.val = val\n        self.left = None\n        self.right = None\n\nroot = TreeNode(10)\nroot.left = TreeNode(5)\nroot.right = TreeNode(15)",
                                            "edge_cases": ["Empty tree (root is None)", "Tree with only one node (root is also the only leaf)"]
                                        },
                                        "intermediate": {
                                            "summary": "Formal tree properties and Depth-First Search traversal orders.",
                                            "explanation": "Depth-First Search (DFS) processes trees in three recursive patterns:\n1. In-order (Left, Node, Right): Visits nodes in ascending sorted order for a BST.\n2. Pre-order (Node, Left, Right): Useful for cloning or serializing trees.\n3. Post-order (Left, Right, Node): Ideal for deleting nodes from leaves up to the root.",
                                            "analogy": "Reading an outline: Preorder reads chapter headers first; Inorder visits subtopics sequentially; Postorder calculates chapter page totals after children are summed.",
                                            "example_code_or_text": "def inorder(node):\n    if not node:\n        return []\n    return inorder(node.left) + [node.val] + inorder(node.right)\n\n# For BST [10, left=5, right=15], inorder produces [5, 10, 15]",
                                            "edge_cases": ["Skewed tree (degrades to linked list with O(N) traversal)", "Duplicate keys in Binary Search Tree"]
                                        },
                                        "advanced": {
                                            "summary": "Balanced search trees, recurrence relations, and traversal time/space complexity.",
                                            "explanation": "Standard BST operations degrade from O(log N) to O(N) when data is inserted in sorted order (creating a degenerate degenerate linked list). Self-balancing variants such as AVL trees enforce |height(left) - height(right)| <= 1 via tree rotations, while Red-Black trees use color-invariant balancing. Traversal space complexity is O(H) where H is tree height, matching recursion call stack depth.",
                                            "analogy": "A perfectly balanced mobile sculpture where every arm hangs horizontally without tilting to one side.",
                                            "example_code_or_text": "# Iterative In-order using explicit call stack (O(H) space):\ndef inorder_iterative(root):\n    stack, res = [], []\n    curr = root\n    while curr or stack:\n        while curr:\n            stack.append(curr)\n            curr = curr.left\n        curr = stack.pop()\n        res.append(curr.val)\n        curr = curr.right\n    return res",
                                            "edge_cases": ["Morris Traversal achieving O(1) auxiliary space via threaded temporary back-pointers", "Integer overflow during node height calculations"]
                                        }
                                    },
                                    "worked_example": {
                                        "problem": "Given the BST with Root [10], Left Child [5], Right Child [15], Left-Left Child [2], Left-Right Child [7], Right-Right Child [20]: determine the In-order and Pre-order traversals.",
                                        "steps": [
                                            "Step 1 (Inorder L-N-R): Start at root 10 -> traverse Left to 5 -> traverse Left to 2. Node 2 has no left child, so visit [2].",
                                            "Step 2: Return to parent 5, visit [5]. Move to Right child 7, visit [7]. Left subtree complete: [2, 5, 7].",
                                            "Step 3: Visit root node [10]. Move to Right subtree: Node 15 has no left child, visit [15]. Move to right child 20, visit [20].",
                                            "Step 4 (Result): In-order sequence = [2, 5, 7, 10, 15, 20] (Sorted).",
                                            "Step 5 (Preorder N-L-R): Visit Node 10 -> Left 5 -> Left 2 -> Right 7 -> Right 15 -> Right 20 = [10, 5, 2, 7, 15, 20]."
                                        ]
                                    },
                                    "visual_component": {
                                        "title": "Binary Search Tree Architecture",
                                        "description": "Visualizing nodes, parent-child edges, and depth levels.",
                                        "render_type": "ascii_diagram"
                                    },
                                    "try_it_yourself": {
                                        "prompt": "If you insert the value 12 into the BST above, which node will become its direct parent, and will it be a left or right child?",
                                        "hint": "Compare 12 with root (10): 12 > 10, so go right to 15. Then compare 12 with 15: is 12 less than or greater than 15?",
                                        "solution": "Node 15 is its parent. Since 12 < 15, 12 becomes the LEFT child of Node 15."
                                    },
                                    "key_takeaways": [
                                        "A Binary Tree node has at most two children (left and right).",
                                        "In a BST, all keys in the left subtree are smaller than the node, and all keys in the right subtree are greater.",
                                        "In-order traversal of a BST always yields keys in ascending sorted order.",
                                        "Balanced BST lookup takes O(log N) time, while unbalanced takes O(N)."
                                    ]
                                },
                                "knowledge_checks": [
                                    {
                                        "id": "kc-tree-1",
                                        "question": "Which tree traversal order visits nodes in strictly ascending numerical order for any valid Binary Search Tree?",
                                        "options": ["Pre-order (Node, Left, Right)", "In-order (Left, Node, Right)", "Post-order (Left, Right, Node)", "Level-order (Breadth First)"],
                                        "correct_index": 1,
                                        "explanation": "In-order traversal visits the left subtree (all smaller values), then the node itself, then the right subtree (all larger values), which naturally guarantees sorted ascending output.",
                                        "concept_tested": "Tree Traversals",
                                        "order_index": 1
                                    },
                                    {
                                        "id": "kc-tree-2",
                                        "question": "What is the worst-case time complexity of searching for an element in an unbalanced/skewed Binary Search Tree of N nodes?",
                                        "options": ["O(1)", "O(log N)", "O(N)", "O(N log N)"],
                                        "correct_index": 2,
                                        "explanation": "When elements are inserted in already sorted order, a standard BST degenerates into a single-chain linked list with height N, resulting in O(N) worst-case search.",
                                        "concept_tested": "BST Complexity",
                                        "order_index": 2
                                    },
                                    {
                                        "id": "kc-tree-3",
                                        "question": "What is the maximum number of nodes at level 'L' of a binary tree (where the root is at level 0)?",
                                        "options": ["2^L", "2^(L + 1) - 1", "L^2", "2 * L"],
                                        "correct_index": 0,
                                        "explanation": "Level 0 has 2^0 = 1 node (root), level 1 has 2^1 = 2 nodes, level 2 has 2^2 = 4 nodes, and generally level L has at most 2^L nodes.",
                                        "concept_tested": "Tree Capacity Formula",
                                        "order_index": 3
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "subj-os",
                "title": "Operating Systems",
                "description": "Process synchronization, concurrency, memory management, and deadlock handling.",
                "icon": "fas fa-cogs",
                "order_index": 2,
                "modules": [
                    {
                        "id": "mod-deadlocks",
                        "title": "Concurrency & Deadlocks",
                        "description": "Resource contention, mutual exclusion, Coffman conditions, and deadlock avoidance.",
                        "order_index": 1,
                        "topics": [
                            {
                                "id": "topic-deadlocks",
                                "slug": "operating-systems-deadlocks",
                                "title": "Deadlocks & Coffman Conditions",
                                "summary": "Master the 4 necessary conditions for deadlocks, Resource Allocation Graphs (RAG), and Banker's Algorithm avoidance.",
                                "est_minutes": 20,
                                "difficulty": "Intermediate",
                                "visual_type": "flow_diagram",
                                "visual_data": """[Process P1] -- Holds --> (Resource R1)
      ^                         |
      |                         v
(Resource R2) <-- Holds -- [Process P2]
   ^ Waits                     | Waits
   +---------------------------+""",
                                "content": {
                                    "what_is_it": "A Deadlock is a permanent stall condition where a set of concurrent processes are blocked because each process is holding a resource and waiting for another resource acquired by some other process in the same set.",
                                    "why_it_matters": "In multi-threaded servers and distributed systems, an unhandled deadlock freezes entire databases and operating system kernels. Understanding deadlock conditions allows engineers to design lock-free architectures or enforce lock acquisition hierarchies.",
                                    "explanations": {
                                        "beginner": {
                                            "summary": "Think of a gridlock at a 4-way traffic intersection.",
                                            "explanation": "Car North is waiting for Car East to move; Car East is waiting for Car South; Car South is waiting for Car West; Car West is waiting for Car North. No one can move forward until someone backs up.",
                                            "analogy": "Two people eating at a table with only one fork and one knife. Person A picks up the fork and waits for the knife. Person B picks up the knife and waits for the fork. Neither can eat.",
                                            "example_code_or_text": "# Classic Deadlock scenario in Python threading:\n# Thread 1 locks A, waits for B\n# Thread 2 locks B, waits for A",
                                            "edge_cases": ["Starvation vs Deadlock: Starvation means a process waits indefinitely while others make progress; in Deadlock, NO process makes progress."]
                                        },
                                        "intermediate": {
                                            "summary": "The 4 Coffman Conditions must hold simultaneously for a deadlock to occur.",
                                            "explanation": "E.G. Coffman Jr. proved in 1971 that deadlock requires all 4 conditions:\n1. Mutual Exclusion: At least one resource must be non-shareable.\n2. Hold and Wait: A process holds at least one resource while requesting additional ones.\n3. No Preemption: Resources cannot be forcibly seized from a process.\n4. Circular Wait: A closed chain of processes exists such that P(i) waits for a resource held by P(i+1).",
                                            "analogy": "A circular handshake where each person holds the left hand of the person to their right and waits for them to let go.",
                                            "example_code_or_text": "import threading\nlock1 = threading.Lock()\nlock2 = threading.Lock()\n\n# Prevention: Always acquire locks in the same global order\n# with lock1:\n#     with lock2:\n#         do_work()",
                                            "edge_cases": ["If resources have multiple instances, a cycle in the Resource Allocation Graph does NOT guarantee a deadlock, only indicates potential deadlock."]
                                        },
                                        "advanced": {
                                            "summary": "Banker's Algorithm and Deadlock Avoidance via Safe States.",
                                            "explanation": "Deadlock avoidance dynamically examines resource-allocation state to ensure that a circular wait condition can never materialize. Dijkstra's Banker's Algorithm simulates resource allocation: an allocation is granted only if the resulting state is 'Safe'—meaning there exists at least one sequence of execution where all processes can finish with available and reclaimed resources.",
                                            "analogy": "A bank that never lends out all cash so it can always satisfy at least one client's full credit line to completion.",
                                            "example_code_or_text": "# Safe State Condition:\n# Need[i][j] = Max[i][j] - Allocation[i][j]\n# If Need[i] <= Available, simulate execution, Available += Allocation[i]",
                                            "edge_cases": ["Deadlock Detection vs Prevention: Prevention restricts how requests are made; Detection allows deadlocks to happen and recovers via process termination."]
                                        }
                                    },
                                    "worked_example": {
                                        "problem": "Examine a system with 3 processes (P0, P1, P2) and 12 units of magnetic tape drives. Currently allocated: P0 has 5, P1 has 2, P2 has 2 (Total allocated = 9, Available = 3). Max requirements: P0 needs 10, P1 needs 4, P2 needs 9. Is the system in a Safe State?",
                                        "steps": [
                                            "Step 1: Compute Need vector: Need = Max - Allocation. Need(P0)=5, Need(P1)=2, Need(P2)=7. Available = 12 - 9 = 3.",
                                            "Step 2: Check which process can be satisfied: Can P0 (needs 5) with Available (3)? No. Can P1 (needs 2) with Available (3)? YES (2 <= 3).",
                                            "Step 3: Allocate to P1. When P1 completes, it returns all its allocated drives (2) + initial Available (3) = 5 drives now available.",
                                            "Step 4: Now Available = 5. Can P0 (needs 5) be satisfied? YES (5 <= 5). P0 completes and returns 5 -> Available becomes 5 + 5 = 10.",
                                            "Step 5: Now Available = 10. Can P2 (needs 7) be satisfied? YES (7 <= 10). P2 completes.",
                                            "Step 6: Safe sequence exists: <P1, P0, P2>. Therefore, the system is in a SAFE STATE."
                                        ]
                                    },
                                    "visual_component": {
                                        "title": "Resource Allocation Graph Cycle",
                                        "description": "Visualizing circular wait edges between processes and resources.",
                                        "render_type": "ascii_diagram"
                                    },
                                    "try_it_yourself": {
                                        "prompt": "If an operating system eliminates the 'Hold and Wait' condition by requiring processes to request all needed resources at once before execution, what is one major drawback?",
                                        "hint": "Consider resource utilization: what happens if a resource is only needed for 2 seconds at the very end of a 1-hour job?",
                                        "solution": "Poor resource utilization and potential starvation. Resources remain locked for the entire duration even when not actively in use, preventing other processes from executing."
                                    },
                                    "key_takeaways": [
                                        "Deadlock requires all 4 Coffman conditions to hold simultaneously.",
                                        "Breaking even ONE condition (e.g. enforcing strict lock ordering to eliminate Circular Wait) prevents deadlocks completely.",
                                        "A cycle in a Resource Allocation Graph guarantees deadlock ONLY when every resource type has exactly 1 instance.",
                                        "Banker's Algorithm ensures the system never enters an Unsafe State."
                                    ]
                                },
                                "knowledge_checks": [
                                    {
                                        "id": "kc-dl-1",
                                        "question": "Which of the following is NOT one of the four necessary Coffman conditions for a deadlock to occur?",
                                        "options": ["Mutual Exclusion", "Hold and Wait", "Preemptive Scheduling", "Circular Wait"],
                                        "correct_index": 2,
                                        "explanation": "The condition is 'No Preemption' (resources CANNOT be forcibly seized). If preemption is allowed, deadlocks can be resolved by revoking resources.",
                                        "concept_tested": "Coffman Conditions",
                                        "order_index": 1
                                    },
                                    {
                                        "id": "kc-dl-2",
                                        "question": "How can a software engineer eliminate the 'Circular Wait' condition in concurrent multithreaded applications?",
                                        "options": ["Never allow threads to create child threads", "Enforce a strict global ordering for acquiring locks across all threads", "Allow only one single thread to run at a time", "Disable all mutex locks"],
                                        "correct_index": 1,
                                        "explanation": "If all threads acquire locks in the exact same global order (e.g., always Lock A before Lock B), a circular wait cycle becomes mathematically impossible.",
                                        "concept_tested": "Deadlock Prevention",
                                        "order_index": 2
                                    },
                                    {
                                        "id": "kc-dl-3",
                                        "question": "In a system where every resource type has multiple identical instances, what does a cycle in the Resource Allocation Graph indicate?",
                                        "options": ["Definite deadlock", "No deadlock can ever occur", "Deadlock MAY exist, but is not guaranteed", "The system has crashed"],
                                        "correct_index": 2,
                                        "explanation": "With multiple instances, a cycle is a necessary condition for deadlock, but NOT sufficient. Another process outside the cycle might release a resource of that type, breaking the stall.",
                                        "concept_tested": "RAG Multi-instance Properties",
                                        "order_index": 3
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "subj-ml",
                "title": "Machine Learning",
                "description": "Supervised and unsupervised models, optimization algorithms, and loss functions.",
                "icon": "fas fa-brain",
                "order_index": 3,
                "modules": [
                    {
                        "id": "mod-regression",
                        "title": "Supervised Learning: Regression",
                        "description": "Predicting continuous numeric outcomes using linear hypotheses and gradient descent.",
                        "order_index": 1,
                        "topics": [
                            {
                                "id": "topic-linear-regression",
                                "slug": "linear-regression-and-gradient-descent",
                                "title": "Linear Regression & Gradient Descent",
                                "summary": "Formulate the linear hypothesis y = wx + b, calculate Mean Squared Error (MSE), and update weights via Gradient Descent.",
                                "est_minutes": 25,
                                "difficulty": "Intermediate",
                                "visual_type": "scatter_diagram",
                                "visual_data": """y ^
  |          * (data point)
  |        /
  |      *  <-- Best Fit Line: y = wx + b
  |    /   *
  |  *   *
  +------------------> x""",
                                "content": {
                                    "what_is_it": "Linear Regression is a foundational supervised learning algorithm that models the linear relationship between a scalar dependent variable (target y) and one or more explanatory independent variables (features x).",
                                    "why_it_matters": "From predicting house prices, stock trends, and customer lifetime value to serving as the building block for neural network layers, linear models provide both baseline performance and high interpretability.",
                                    "explanations": {
                                        "beginner": {
                                            "summary": "Drawing the best fitting straight line through a scatter of points.",
                                            "explanation": "Imagine plotting study hours on the X-axis and exam scores on the Y-axis. The points scatter upward. Linear regression calculates the single line y = mx + c that stays as close as possible to all points at once.",
                                            "analogy": "Stretching a rubber band through the center of a cloud of pins so that the total pull from all pins is balanced.",
                                            "example_code_or_text": "# Predict score based on study hours:\nhours = 5\nweight = 8   # each hour gives 8 marks\nbias = 20    # baseline starting score\nscore = weight * hours + bias  # 60 marks",
                                            "edge_cases": ["Non-linear data: A straight line cannot accurately capture curved or exponential relationships."]
                                        },
                                        "intermediate": {
                                            "summary": "Mean Squared Error loss and Gradient Descent optimization.",
                                            "explanation": "We evaluate how well a line fits using Mean Squared Error: J(w,b) = (1/2m) * sum((y_pred - y_true)^2). We find optimal w and b using Gradient Descent: iteratively step in the opposite direction of the partial derivatives with learning rate alpha: w := w - alpha * (dJ/dw).",
                                            "analogy": "Walking down a foggy hill to reach the lowest valley by feeling the steepest downward slope with your feet.",
                                            "example_code_or_text": "import numpy as np\n# Gradient descent step\nw = 0.0\nb = 0.0\nlr = 0.01\n# dj_dw = (1/m) * sum((w*x + b - y) * x)\n# w = w - lr * dj_dw",
                                            "edge_cases": ["Learning rate too large causes divergence; learning rate too small leads to extremely slow convergence."]
                                        },
                                        "advanced": {
                                            "summary": "The Normal Equation, multicollinearity, and L1/L2 Regularization.",
                                            "explanation": "Linear regression parameters can be solved analytically via the Normal Equation: theta = (X^T * X)^(-1) * X^T * y. However, matrix inversion takes O(D^3) time, making Gradient Descent preferable when feature count D is large. To prevent overfitting in high dimensions, Ridge (L2 penalty) and Lasso (L1 penalty causing sparsity) regularization terms are added to the cost function.",
                                            "analogy": "Applying a leash to weights so no single feature dominates the model's predictions.",
                                            "example_code_or_text": "# Ridge Cost: J(w) = MSE(w) + lambda * sum(w_i^2)\n# Lasso Cost: J(w) = MSE(w) + lambda * sum(|w_i|)",
                                            "edge_cases": ["Singular matrix (X^T * X not invertible) due to collinear features; solve via pseudo-inverse or regularization."]
                                        }
                                    },
                                    "worked_example": {
                                        "problem": "Given 2 training points: (x=1, y=2) and (x=2, y=4). Starting with w=0, b=0, and learning rate alpha=0.1, compute the parameter updates for one gradient descent iteration.",
                                        "steps": [
                                            "Step 1: Compute predictions: y_hat1 = 0(1) + 0 = 0; y_hat2 = 0(2) + 0 = 0.",
                                            "Step 2: Compute errors: e1 = (0 - 2) = -2; e2 = (0 - 4) = -4.",
                                            "Step 3: Compute gradients for w (m=2): dJ/dw = (1/2) * [(-2)*1 + (-4)*2] = (1/2) * [-2 - 8] = -5.0.",
                                            "Step 4: Compute gradients for b: dJ/db = (1/2) * [(-2) + (-4)] = -3.0.",
                                            "Step 5: Update weights: w_new = 0 - 0.1 * (-5.0) = +0.5; b_new = 0 - 0.1 * (-3.0) = +0.3.",
                                            "Step 6: New hypothesis after 1 step: y = 0.5x + 0.3 (moving in the correct positive direction!)."
                                        ]
                                    },
                                    "visual_component": {
                                        "title": "Linear Regression Best-Fit Line",
                                        "description": "Visualizing residuals between predictions and observed training values.",
                                        "render_type": "ascii_diagram"
                                    },
                                    "try_it_yourself": {
                                        "prompt": "If your gradient descent algorithm's cost J increases with each iteration instead of decreasing, what is the most likely cause?",
                                        "hint": "Think about the size of the steps taken on the error surface.",
                                        "solution": "The learning rate (alpha) is too large, causing the optimization steps to overshoot the minimum and oscillate outwards toward divergence."
                                    },
                                    "key_takeaways": [
                                        "Linear Regression predicts a continuous target using the equation y = wx + b.",
                                        "The Mean Squared Error (MSE) penalizes larger prediction errors quadratically.",
                                        "Gradient Descent iteratively adjusts weights in the negative gradient direction.",
                                        "Feature scaling (e.g. z-score normalization) ensures gradient descent converges efficiently."
                                    ]
                                },
                                "knowledge_checks": [
                                    {
                                        "id": "kc-lr-1",
                                        "question": "What is the primary loss function conventionally minimized in standard Linear Regression?",
                                        "options": ["Cross-Entropy Loss", "Mean Squared Error (MSE)", "Hinge Loss", "Kullback-Leibler Divergence"],
                                        "correct_index": 1,
                                        "explanation": "Linear regression minimizes the average squared difference between predictions and actual targets (Mean Squared Error).",
                                        "concept_tested": "Loss Functions",
                                        "order_index": 1
                                    },
                                    {
                                        "id": "kc-lr-2",
                                        "question": "What happens if the learning rate alpha is set excessively high during Gradient Descent?",
                                        "options": ["The algorithm reaches the global minimum instantly", "The parameters fail to update", "The cost function can overshoot the minimum and diverge to infinity", "The model underfits due to zero gradients"],
                                        "correct_index": 2,
                                        "explanation": "A learning rate that is too large overshoots the valley of the cost curve, causing oscillations that grow larger and diverge.",
                                        "concept_tested": "Optimization Dynamics",
                                        "order_index": 2
                                    },
                                    {
                                        "id": "kc-lr-3",
                                        "question": "Which regularization technique adds the sum of the absolute values of the coefficients (L1 penalty), driving non-essential feature weights to exactly zero?",
                                        "options": ["Ridge Regression", "Lasso Regression", "Logistic Regression", "Polynomial Expansion"],
                                        "correct_index": 1,
                                        "explanation": "Lasso (L1) uses absolute weight penalties, which produces sparse models where uninformative feature weights become exactly 0.",
                                        "concept_tested": "Regularization",
                                        "order_index": 3
                                    }
                                ]
                            }
                        ]
                    }
                ]
            }
        ]
    },
    {
        "id": "course-programming",
        "title": "Programming & Software Engineering",
        "category": "Programming",
        "description": "Object-oriented design, language paradigms, and core patterns across Python and Java.",
        "icon": "fas fa-code",
        "level": "All Levels",
        "badge": "Practical Engineering",
        "order_index": 2,
        "subjects": [
            {
                "id": "subj-python",
                "title": "Python Development",
                "description": "Modern Python idioms, OOP, decorators, and scalable code organization.",
                "icon": "fab fa-python",
                "order_index": 1,
                "modules": [
                    {
                        "id": "mod-python-oop",
                        "title": "Object-Oriented Programming (OOP)",
                        "description": "Classes, objects, encapsulation, inheritance, and the self parameter.",
                        "order_index": 1,
                        "topics": [
                            {
                                "id": "topic-python-oop",
                                "slug": "python-classes-and-objects",
                                "title": "Classes, Objects & Encapsulation",
                                "summary": "Understand blueprints vs instances, dunder init, instance state encapsulation, and method dispatching in Python.",
                                "est_minutes": 20,
                                "difficulty": "Beginner",
                                "visual_type": "uml_diagram",
                                "visual_data": """+------------------------------+
|         class Car            |
+------------------------------+
| - make: str                  |
| - model: str                 |
| - speed: int = 0             |
+------------------------------+
| + accelerate(amount: int)    |
| + brake(amount: int)         |
+------------------------------+
               ^
               | Instantiates
[my_car = Car('Tesla', 'Model 3')]""",
                                "content": {
                                    "what_is_it": "Object-Oriented Programming (OOP) is a programming paradigm based on the concept of 'objects', which contain data (attributes/properties) and code (methods/functions) bundled together.",
                                    "why_it_matters": "Real-world software systems require modularity, reusability, and encapsulation to prevent messy global state bugs. Python OOP powers web frameworks like Django and Flask, data pipelines, and machine learning models.",
                                    "explanations": {
                                        "beginner": {
                                            "summary": "A Class is a blueprint (cookie cutter); an Object is the actual item created from it (the cookie).",
                                            "explanation": "If you are building an architectural blueprint for a house, the blueprint specifies doors and windows. You cannot sleep in a blueprint. You construct a physical house (an Object/Instance) from that blueprint.",
                                            "analogy": "Cookie cutter = Class; Baked chocolate chip cookie = Object instance.",
                                            "example_code_or_text": "class Dog:\n    def __init__(self, name, breed):\n        self.name = name\n        self.breed = breed\n\n    def bark(self):\n        return f'{self.name} says Woof!'\n\n# Creating an object:\npuppy = Dog('Buddy', 'Golden Retriever')\nprint(puppy.bark()) # Buddy says Woof!",
                                            "edge_cases": ["Forgetting 'self' as the first parameter of an instance method causes a TypeError when calling."]
                                        },
                                        "intermediate": {
                                            "summary": "The role of __init__, self parameter, and encapsulation.",
                                            "explanation": "In Python, `__init__` is the constructor method called automatically when creating an instance. `self` is an explicit reference to the current instance being manipulated. Encapsulation restricts direct modification of internal state by convention using a leading underscore (`_protected`) or double underscore (`__private` name mangling).",
                                            "analogy": "Your car dashboard: you press the accelerator pedal (public interface) without needing to manually squirt fuel into the engine cylinders (private encapsulated details).",
                                            "example_code_or_text": "class BankAccount:\n    def __init__(self, owner, balance=0):\n        self.owner = owner\n        self._balance = balance\n\n    def deposit(self, amount):\n        if amount > 0:\n            self._balance += amount\n            return True\n        return False\n\n    @property\n    def balance(self):\n        return self._balance",
                                            "edge_cases": ["Class variables vs Instance variables: modifying a class variable through an instance inadvertently creates an instance attribute of the same name."]
                                        },
                                        "advanced": {
                                            "summary": "Method Resolution Order (MRO), dunder methods, and metaclasses.",
                                            "explanation": "Python resolves attribute lookups through the C3 Linearization algorithm to determine Method Resolution Order (MRO) in multiple inheritance hierarchies (`ClassName.__mro__`). Python classes are themselves runtime instances of `type`, allowing dynamic metaprogramming through metaclasses and `__init_subclass__` hooks.",
                                            "analogy": "A court of appeals: if local municipal rules don't define an answer, the case ascends upward through state and federal supreme courts in a defined order.",
                                            "example_code_or_text": "class AuditedMeta(type):\n    def __new__(cls, name, bases, dct):\n        print(f'Registering class: {name}')\n        return super().__new__(cls, name, bases, dct)\n\nclass SecureService(metaclass=AuditedMeta):\n    pass",
                                            "edge_cases": ["The Diamond Problem in multiple inheritance resolved predictably via C3 linearization."]
                                        }
                                    },
                                    "worked_example": {
                                        "problem": "Create a `Student` class that tracks a name and a list of grades. Implement methods to `add_grade(score)` and `get_gpa()`. Show instantiation and usage.",
                                        "steps": [
                                            "Step 1: Define class Student with `def __init__(self, name):` initializing `self.name = name` and `self.grades = []`.",
                                            "Step 2: Implement `add_grade(self, score)`: validate `0 <= score <= 100`, then append to `self.grades`.",
                                            "Step 3: Implement `get_gpa(self)`: if not `self.grades`, return 0.0; else return `round(sum(self.grades) / len(self.grades), 2)`.",
                                            "Step 4: Instantiate: `s = Student('Devi Sri')`.",
                                            "Step 5: Call: `s.add_grade(95); s.add_grade(88)`.",
                                            "Step 6: Compute: `s.get_gpa()` correctly outputs `91.5`."
                                        ]
                                    },
                                    "visual_component": {
                                        "title": "Object Instance Memory Representation",
                                        "description": "Visualizing how instance dictionary namespaces isolate individual object state.",
                                        "render_type": "ascii_diagram"
                                    },
                                    "try_it_yourself": {
                                        "prompt": "What happens if you define a method `def greet():` inside a class without the `self` parameter, and then call `person.greet()`?",
                                        "hint": "Python automatically passes the instance object as the first argument when invoking methods through an object reference.",
                                        "solution": "Python raises a TypeError: greet() takes 0 positional arguments but 1 was given, because 'person' is implicitly passed."
                                    },
                                    "key_takeaways": [
                                        "Classes define structure and behavior; Objects hold unique instance state.",
                                        "The __init__ method initializes newly created instances.",
                                        "The 'self' argument explicitly binds the method call to the specific instance.",
                                        "Encapsulation protects internal state and exposes clean public interfaces."
                                    ]
                                },
                                "knowledge_checks": [
                                    {
                                        "id": "kc-py-1",
                                        "question": "What is the purpose of the 'self' parameter in Python instance methods?",
                                        "options": ["It is a reserved Python keyword for importing global variables", "It refers to the specific instance on which the method is called", "It points to the parent superclass", "It creates a copy of the function in memory"],
                                        "correct_index": 1,
                                        "explanation": "In Python, 'self' represents the instance of the class through which attributes and methods are accessed and modified.",
                                        "concept_tested": "The Self Parameter",
                                        "order_index": 1
                                    },
                                    {
                                        "id": "kc-py-2",
                                        "question": "Where should instance-specific attributes (like unique user IDs) be initialized in Python classes?",
                                        "options": ["Directly in the class body outside functions", "Inside the __init__ constructor method using self.attribute", "Inside a global config file", "Inside the __del__ destructor"],
                                        "correct_index": 1,
                                        "explanation": "Attributes set directly on 'self' inside '__init__' ensure every created object gets its own isolated copy of that data.",
                                        "concept_tested": "Instance State",
                                        "order_index": 2
                                    },
                                    {
                                        "id": "kc-py-3",
                                        "question": "What happens if you assign a mutable list directly inside the class definition: `class Room: attendees = []`?",
                                        "options": ["Each Room instance gets a brand new empty list", "It creates a compiler syntax error", "The list becomes a class variable shared across ALL Room instances", "Python converts the list into a tuple"],
                                        "correct_index": 2,
                                        "explanation": "Defining a mutable variable at the class level shares the exact same reference across every single instance, leading to accidental state contamination.",
                                        "concept_tested": "Class vs Instance Variables",
                                        "order_index": 3
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "subj-java",
                "title": "Java Engineering",
                "description": "Enterprise Java, JVM architecture, concurrency, and the Collections framework.",
                "icon": "fab fa-java",
                "order_index": 2,
                "modules": [
                    {
                        "id": "mod-java-collections",
                        "title": "Java Collections Framework",
                        "description": "Lists, Sets, Maps, time complexities, and generics.",
                        "order_index": 1,
                        "topics": [
                            {
                                "id": "topic-java-collections",
                                "slug": "java-collections-and-generics",
                                "title": "Collections: Lists, Sets & HashMaps",
                                "summary": "Compare ArrayList vs LinkedList, HashSet uniqueness, and HashMap bucket collision handling in Java.",
                                "est_minutes": 25,
                                "difficulty": "Intermediate",
                                "visual_type": "table_diagram",
                                "visual_data": """Collection | Access Time | Insert Time | Ordering
ArrayList  | O(1)        | O(N) (end O(1)*) | Index preserved
LinkedList | O(N)        | O(1) at pointers | Insertion order
HashSet    | O(1) avg    | O(1) avg         | No order
HashMap    | O(1) avg    | O(1) avg         | Key -> Value pairs""",
                                "content": {
                                    "what_is_it": "The Java Collections Framework (JCF) is a unified architecture for representing and manipulating collections of objects, consisting of interfaces (List, Set, Queue, Map) and high-performance implementations (ArrayList, HashSet, HashMap).",
                                    "why_it_matters": "Choosing the wrong collection type can destroy system performance. For instance, repeatedly calling get(i) on a LinkedList inside a loop results in O(N^2) quadratic catastrophe, whereas ArrayList performs it in O(1) constant time.",
                                    "explanations": {
                                        "beginner": {
                                            "summary": "Lists are ordered sequences; Sets store unique items; Maps are dictionaries.",
                                            "explanation": "A List is like a numbered grocery receipt: item 1, item 2, item 3. A Set is like a bag of unique marbles: you cannot put the exact same marble in twice. A Map is a phonebook: search by person's name (Key) to get their phone number (Value).",
                                            "analogy": "A coat check: you give a ticket number (Key) and receive your specific winter jacket (Value).",
                                            "example_code_or_text": "List<String> fruits = new ArrayList<>();\nfruits.add(\"Apple\");\nfruits.add(\"Banana\");\n\nMap<String, Integer> stock = new HashMap<>();\nstock.put(\"Apple\", 50);\nint count = stock.get(\"Apple\"); // 50",
                                            "edge_cases": ["Calling get() with a key not present in a HashMap returns null, which can trigger a NullPointerException if unboxed to a primitive int."]
                                        },
                                        "intermediate": {
                                            "summary": "HashMap internals: buckets, hash codes, and collision resolution.",
                                            "explanation": "Java's HashMap works on the principle of Hashing. It maintains an array of Node buckets. When you call `put(key, value)`, Java calculates `key.hashCode()`, computes the bucket index via `(n - 1) & hash`. If two distinct keys map to the same bucket (a collision), they are stored as a linked list. In Java 8+, if a bucket exceeds 8 nodes, it treeifies into a Red-Black tree, improving worst-case search from O(N) to O(log N).",
                                            "analogy": "An organizer with 16 mailboxes. If two letters have the same mailbox number, you clip them together inside that mailbox.",
                                            "example_code_or_text": "// Custom class as HashMap key MUST override both equals and hashCode!\nclass User {\n    String id;\n    @Override\n    public boolean equals(Object o) { ... }\n    @Override\n    public int hashCode() { return Objects.hash(id); }\n}",
                                            "edge_cases": ["Failing to override hashCode() when overriding equals() violates the Java contract and breaks HashMap lookups."]
                                        },
                                        "advanced": {
                                            "summary": "Concurrent collections, load factors, and rehashing overhead.",
                                            "explanation": "HashMap is NOT thread-safe. Concurrent modifications can lead to race conditions. For concurrent execution, `ConcurrentHashMap` uses segmented bucket-level striping and CAS (Compare-And-Swap) operations without locking the entire table. The `loadFactor` (default 0.75) determines when the capacity doubles via rehashing (`newCap = oldCap << 1`), which is an O(N) reallocation.",
                                            "analogy": "A restaurant expanding its dining room when tables are 75% full so wait times never spike.",
                                            "example_code_or_text": "ConcurrentMap<String, Integer> safeMap = new ConcurrentHashMap<>();\nsafeMap.computeIfAbsent(\"visitors\", k -> 0);",
                                            "edge_cases": ["WeakHashMap using WeakReferences for keys to enable garbage collection of unused cache entries."]
                                        }
                                    },
                                    "worked_example": {
                                        "problem": "Given a list of words: ['apple', 'banana', 'apple', 'orange', 'banana', 'apple']. Use a Java Map to compute the frequency count of each word.",
                                        "steps": [
                                            "Step 1: Declare `Map<String, Integer> counts = new HashMap<>();`.",
                                            "Step 2: Iterate through each word: `for (String word : words) { ... }`.",
                                            "Step 3: In Java 8+, use `counts.put(word, counts.getOrDefault(word, 0) + 1);`.",
                                            "Step 4: After processing, the map contains: {'apple': 3, 'banana': 2, 'orange': 1}.",
                                            "Step 5: Verify lookup: `counts.get('apple')` yields 3 in O(1) time."
                                        ]
                                    },
                                    "visual_component": {
                                        "title": "HashMap Bucket and Collision Architecture",
                                        "description": "Visualizing index calculation and linked/treeified bucket chains.",
                                        "render_type": "ascii_diagram"
                                    },
                                    "try_it_yourself": {
                                        "prompt": "If you need a collection that preserves the exact order elements were added AND provides instant O(1) contains() checks without duplicates, which class should you use?",
                                        "hint": "It combines a hash table with a linked list running through all its entries.",
                                        "solution": "LinkedHashSet! It maintains insertion order while offering O(1) Set operations."
                                    },
                                    "key_takeaways": [
                                        "ArrayList offers O(1) random index access but O(N) middle insertions.",
                                        "LinkedList offers O(1) pointer-based insertions but O(N) indexed access.",
                                        "HashMap provides average O(1) key-value lookup using hashCode().",
                                        "Classes used as HashMap keys MUST implement both equals() and hashCode()."
                                    ]
                                },
                                "knowledge_checks": [
                                    {
                                        "id": "kc-java-1",
                                        "question": "What is the average time complexity of finding a value by key in a standard Java HashMap?",
                                        "options": ["O(1)", "O(log N)", "O(N)", "O(N^2)"],
                                        "correct_index": 0,
                                        "explanation": "Assuming a well-distributed hash function, HashMap locates the bucket index in constant O(1) time.",
                                        "concept_tested": "HashMap Complexity",
                                        "order_index": 1
                                    },
                                    {
                                        "id": "kc-java-2",
                                        "question": "What happens in Java 8+ when a single HashMap bucket has more than 8 colliding entries?",
                                        "options": ["An OutOfMemoryError is thrown", "The entire HashMap crashes", "The bucket's linked list is converted into a balanced Red-Black tree", "The oldest elements are automatically deleted"],
                                        "correct_index": 2,
                                        "explanation": "To prevent worst-case O(N) performance degradation during hash collisions, Java 8 converts the linked list to a balanced Red-Black tree with O(log N) lookup.",
                                        "concept_tested": "Java 8 Treeification",
                                        "order_index": 2
                                    },
                                    {
                                        "id": "kc-java-3",
                                        "question": "Which interface should you select when you need to prevent duplicate items from being stored?",
                                        "options": ["List", "Queue", "Set", "Vector"],
                                        "correct_index": 2,
                                        "explanation": "The Set interface (e.g. HashSet, TreeSet) mathematically models a collection that contains no pair of elements e1 and e2 such that e1.equals(e2).",
                                        "concept_tested": "Collection Types",
                                        "order_index": 3
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "subj-javascript",
                "title": "Modern JavaScript & Asynchronous Architecture",
                "description": "Event Loop mechanics, asynchronous programming, Promises, and robust async/await execution.",
                "icon": "fab fa-js",
                "order_index": 3,
                "modules": [
                    {
                        "id": "mod-async-js",
                        "title": "Asynchronous JavaScript & Promises",
                        "description": "Event loop execution phases, Promise states, and async/await syntax.",
                        "order_index": 1,
                        "topics": [
                            {
                                "id": "topic-javascript-async",
                                "slug": "asynchronous-javascript-promises-and-async-await",
                                "title": "Asynchronous JavaScript: Promises & Async/Await",
                                "summary": "Master asynchronous JavaScript execution, callback queues, the Event Loop, Promises, and robust async/await error handling.",
                                "est_minutes": 25,
                                "difficulty": "Intermediate",
                                "visual_type": "event_loop_diagram",
                                "visual_data": """[Call Stack]   <--- Single Threaded Execution
       |
[Web APIs]      (fetch, timers, DOM events)
       |
[Microtask Queue] (Promises .then/catch)  <-- Priority
       |
[Macrotask Queue] (setTimeout, setInterval)
       |
[Event Loop]    Pushes tasks onto Call Stack when empty""",
                                "content": {
                                    "what_is_it": "JavaScript is a single-threaded runtime with an event-driven concurrency model. Asynchronous operations (network requests, timers, disk I/O) are delegated to the browser or Node.js environment, allowing the main execution thread to remain non-blocking while Promises manage eventual completion or failure.",
                                    "why_it_matters": "In modern web applications, blocking the main thread freezes the entire browser UI. Asynchronous programming with Promises and async/await is required to fetch REST API data, handle user events, and coordinate background workflows without degrading user experience.",
                                    "explanations": {
                                        "beginner": {
                                            "summary": "Think of asynchronous JavaScript like ordering at a busy cafe.",
                                            "explanation": "In a synchronous line, each customer would order and wait at the register while their coffee brews, blocking everyone behind them. In asynchronous JavaScript, you place your order, get a ticket (a Promise), and step aside. When your coffee is ready, your ticket number is called from the queue.",
                                            "analogy": "A restaurant buzzer that vibrates when your table or meal is ready.",
                                            "example_code_or_text": "// Basic async/await fetch in JavaScript\nasync function fetchUserData(userId) {\n    try {\n        const response = await fetch(`/api/users/${userId}`);\n        const data = await response.json();\n        return data;\n    } catch (error) {\n        console.error('Failed to load user:', error);\n    }\n}",
                                            "edge_cases": ["Forgetting to await a Promise returns the pending Promise object itself instead of the resolved value."]
                                        },
                                        "intermediate": {
                                            "summary": "Promise lifecycle states and the Microtask vs Macrotask Event Loop.",
                                            "explanation": "A Promise exists in one of three mutually exclusive states: pending, fulfilled (resolved), or rejected. When a Promise resolves, its `.then()` or `await` continuation callback is queued in the Microtask Queue. The Event Loop prioritizes the entire Microtask Queue before processing the next Macrotask (such as `setTimeout` or `setInterval`).",
                                            "analogy": "Airport boarding priority: VIP ticket holders in the microtask lane are all seated before regular boarding continues.",
                                            "example_code_or_text": "console.log('1: Start');\nsetTimeout(() => console.log('4: Timeout (Macrotask)'), 0);\nPromise.resolve().then(() => console.log('3: Promise (Microtask)'));\nconsole.log('2: End');\n// Output: 1: Start -> 2: End -> 3: Promise -> 4: Timeout",
                                            "edge_cases": ["Uncaught Promise rejections can crash Node.js processes or trigger global unhandledrejection window events."]
                                        },
                                        "advanced": {
                                            "summary": "Concurrent combinators (Promise.all, allSettled, race) and backpressure.",
                                            "explanation": "`Promise.all([p1, p2])` runs promises concurrently and fails fast if any single promise rejects. Conversely, `Promise.allSettled()` waits for all promises to either resolve or reject, returning individual status descriptors. When coordinating hundreds of API requests, unbounded concurrent promises exhaust socket pools and memory; concurrency pooling (e.g. p-limit) is required to regulate throughput.",
                                            "analogy": "A project manager tracking 5 independent deliverables: Promise.all requires all 5 signed off; allSettled accepts partial completions with status logs.",
                                            "example_code_or_text": "const results = await Promise.allSettled([\n    fetch('/api/profile'),\n    fetch('/api/notifications')\n]);\nconst successful = results.filter(r => r.status === 'fulfilled');",
                                            "edge_cases": ["Unhandled rejections inside Promise.all cause the entire batch to fail immediately, discarding results from pending siblings."]
                                        }
                                    },
                                    "worked_example": {
                                        "problem": "Given two API endpoints `/api/user` and `/api/posts`, fetch both concurrently, handle failures gracefully, and format a combined profile object.",
                                        "steps": [
                                            "Step 1: Use `Promise.allSettled` to initiate both fetch requests concurrently.",
                                            "Step 2: Await `Promise.allSettled([fetch('/api/user'), fetch('/api/posts')])`.",
                                            "Step 3: Check each outcome: if fulfilled, parse JSON; if rejected, provide sensible fallback data.",
                                            "Step 4: Return a unified object `{ user, posts, partial: true/false }`.",
                                            "Step 5: Verify that if `/api/posts` fails with HTTP 500, the user's profile still renders cleanly."
                                        ]
                                    },
                                    "visual_component": {
                                        "title": "JavaScript Event Loop and Task Queues",
                                        "description": "Visualizing how microtasks (Promises) preempt macrotasks (Timers) on the Call Stack.",
                                        "render_type": "event_loop_diagram"
                                    },
                                    "try_it_yourself": {
                                        "prompt": "What does `async function foo() { return 42; }` return when called: the primitive number 42, or a Promise resolving to 42?",
                                        "hint": "Any function declared with the `async` keyword implicitly wraps its return value.",
                                        "solution": "It returns a Promise that resolves to 42! To access the number, you must `await foo()` or call `foo().then(...)`."
                                    },
                                    "key_takeaways": [
                                        "JavaScript is single-threaded; asynchronous APIs prevent UI thread blocking.",
                                        "Promises have 3 states: Pending, Fulfilled, and Rejected.",
                                        "Microtasks (Promises) execute immediately after the current stack, before macrotasks.",
                                        "`async/await` is syntactic sugar over Promises, enabling clean synchronous-looking try/catch error handling."
                                    ]
                                },
                                "knowledge_checks": [
                                    {
                                        "id": "kc-js-async-1",
                                        "question": "Which queue has highest execution priority when the Call Stack empties?",
                                        "options": ["Macrotask Queue (setTimeout)", "Microtask Queue (Promises)", "Rendering Queue", "I/O Poll Queue"],
                                        "correct_index": 1,
                                        "explanation": "The Event Loop drains all pending Microtasks (including Promise .then callbacks) before processing the next Macrotask.",
                                        "concept_tested": "Event Loop Microtask Priority",
                                        "order_index": 1
                                    },
                                    {
                                        "id": "kc-js-async-2",
                                        "question": "What is the primary difference between Promise.all and Promise.allSettled?",
                                        "options": ["Promise.all runs sequentially while allSettled runs in parallel", "Promise.all rejects immediately if any promise fails; allSettled waits for all to finish", "Promise.allSettled only works in browser environments", "Promise.all cannot accept array inputs"],
                                        "correct_index": 1,
                                        "explanation": "Promise.all implements fail-fast behavior, while Promise.allSettled guarantees completion of every item regardless of individual rejections.",
                                        "concept_tested": "Promise Combinator Behavior",
                                        "order_index": 2
                                    },
                                    {
                                        "id": "kc-js-async-3",
                                        "question": "How should errors be caught when using async/await syntax?",
                                        "options": ["Using .catch() chains only", "Using a standard try { ... } catch (err) { ... } block", "Errors cannot be caught in async functions", "By checking window.onerror"],
                                        "correct_index": 1,
                                        "explanation": "When an awaited promise rejects inside an async function, it throws an exception that can be caught using standard try/catch blocks.",
                                        "concept_tested": "Async/Await Error Handling",
                                        "order_index": 3
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "subj-react",
                "title": "Frontend Engineering & React",
                "description": "Component architecture, declarative UI design, props, and modern React hooks.",
                "icon": "fab fa-react",
                "order_index": 4,
                "modules": [
                    {
                        "id": "mod-react-components",
                        "title": "React Components & State Hooks",
                        "description": "Functional components, unidirectional data flow, useState, and useEffect.",
                        "order_index": 1,
                        "topics": [
                            {
                                "id": "topic-react-components",
                                "slug": "react-components-props-and-hooks",
                                "title": "React Components, Props & Hooks",
                                "summary": "Build reusable, declarative user interfaces with React functional components, unidirectional data flow (props), and useState/useEffect hooks.",
                                "est_minutes": 25,
                                "difficulty": "Intermediate",
                                "visual_type": "component_tree_diagram",
                                "visual_data": """[App Root State]
       |
  (props: user)
       v
[Dashboard Container]
   /        \\
(props)   (props)
  v          v
[Sidebar]  [MetricsGrid] ---> [MetricCard useState(count)]""",
                                "content": {
                                    "what_is_it": "React is a component-driven JavaScript library for building user interfaces. Applications are composed of modular functional components that accept read-only inputs ('props') and manage local dynamic state using Hooks (`useState`, `useEffect`). React maintains an in-memory Virtual DOM to calculate minimal real DOM updates.",
                                    "why_it_matters": "Imperative DOM manipulation (e.g. `document.getElementById`) becomes bug-prone and difficult to maintain as web apps scale. React's declarative, component-driven model enforces unidirectional data flow, making UI states predictable, testable, and reusable across large engineering teams.",
                                    "explanations": {
                                        "beginner": {
                                            "summary": "Think of React components like customized LEGO blocks.",
                                            "explanation": "Instead of coding a single gigantic HTML file, you build independent blocks: a NavigationBar, a UserCard, and a Button. Props are the configuration instructions you pass into a block (e.g., button color or user name). State is the component's internal memory that changes over time (e.g., whether a menu is open or closed).",
                                            "analogy": "A customizable car dashboard: the speedometer needle updates dynamically (state) while the dashboard frame remains fixed.",
                                            "example_code_or_text": "function UserCard({ name, role }) {\n    const [likes, setLikes] = useState(0);\n    return (\n        <div className='card'>\n            <h3>{name}</h3>\n            <p>{role}</p>\n            <button onClick={() => setLikes(likes + 1)}>Like ({likes})</button>\n        </div>\n    );\n}",
                                            "edge_cases": ["Directly mutating state (`likes = likes + 1`) will NOT trigger a re-render; always call the setter function (`setLikes`)."]
                                        },
                                        "intermediate": {
                                            "summary": "Component lifecycle, dependency arrays in useEffect, and unidirectional flow.",
                                            "explanation": "`useEffect` lets functional components synchronize with external systems (fetching data, subscribing to events, manipulating DOM). The dependency array controls execution: omitting it runs on every render; an empty array `[]` runs once on mount; specifying `[id]` runs whenever `id` changes. Returning a function from useEffect acts as a cleanup handler on unmount.",
                                            "analogy": "Subscribing to a newsletter: you sign up when you join (mount), receive updates, and cancel your subscription when you move away (cleanup).",
                                            "example_code_or_text": "useEffect(() => {\n    const timer = setInterval(() => tick(), 1000);\n    return () => clearInterval(timer); // Cleanup on unmount!\n}, []);",
                                            "edge_cases": ["Missing dependencies in the useEffect dependency array leads to stale closures and outdated state references."]
                                        },
                                        "advanced": {
                                            "summary": "Custom hooks, reconciliation heuristics, and memoization (useMemo, useCallback).",
                                            "explanation": "React's reconciliation algorithm uses element types and `key` props to determine whether to reuse or reconstruct DOM subtrees. When parent components re-render, child components re-render by default. `React.memo`, `useCallback` (memoizing function references), and `useMemo` (memoizing expensive calculations) preserve referential equality, avoiding unnecessary re-renders in performance-sensitive views.",
                                            "analogy": "A spreadsheet calculating a complex formula: it caches the result and only recalculates when a referenced cell value changes.",
                                            "example_code_or_text": "const memoizedCalculation = useMemo(() => computeHeavyFilter(data), [data]);\nconst handleSelect = useCallback((id) => dispatch({ type: 'SELECT', id }), []);",
                                            "edge_cases": ["Using array index as `key` prop in dynamic lists causes state corruption when items are inserted, deleted, or reordered."]
                                        }
                                    },
                                    "worked_example": {
                                        "problem": "Build an interactive SearchableList component that fetches items from a REST endpoint on mount, filters by user input, and manages loading/error states.",
                                        "steps": [
                                            "Step 1: Declare state variables: `items` (array), `query` (string), `isLoading` (boolean), `error` (null or string).",
                                            "Step 2: Use `useEffect` with dependency array `[]` to fetch data from `/api/items` on mount.",
                                            "Step 3: In the fetch callback, set `items` and toggle `isLoading = false`; in catch, set `error`.",
                                            "Step 4: Compute `filteredItems = items.filter(item => item.name.toLowerCase().includes(query.toLowerCase()))`.",
                                            "Step 5: Render: input field updating `query`, loading spinner if `isLoading`, error alert if `error`, or mapped `<li>` elements using unique IDs as keys."
                                        ]
                                    },
                                    "visual_component": {
                                        "title": "React Component Tree and Unidirectional Data Flow",
                                        "description": "Visualizing how props flow down and state updates trigger re-renders.",
                                        "render_type": "component_tree_diagram"
                                    },
                                    "try_it_yourself": {
                                        "prompt": "If you update a state variable three times consecutively inside a click handler: `setCount(c => c + 1); setCount(c => c + 1); setCount(c => c + 1);`, does React re-render three times or once?",
                                        "hint": "React 18 batches state updates inside event handlers to maximize performance.",
                                        "solution": "React batches them together and re-renders only ONCE, incrementing the count by 3!"
                                    },
                                    "key_takeaways": [
                                        "React components are modular functions returning declarative JSX.",
                                        "Props flow downward (unidirectional); state is local and triggers re-renders on change.",
                                        "Always use unique, stable IDs for list item keys, never arbitrary array indices.",
                                        "`useEffect` coordinates side effects and cleanup functions prevent resource leaks."
                                    ]
                                },
                                "knowledge_checks": [
                                    {
                                        "id": "kc-react-1",
                                        "question": "What is the primary role of props in React components?",
                                        "options": ["To store local mutable component data", "To pass read-only configuration and data down from parent to child", "To manipulate browser history directly", "To style components using CSS"],
                                        "correct_index": 1,
                                        "explanation": "Props are read-only arguments passed into a component to configure its behavior and display data.",
                                        "concept_tested": "React Props Concept",
                                        "order_index": 1
                                    },
                                    {
                                        "id": "kc-react-2",
                                        "question": "What happens if you omit the dependency array in a useEffect hook call (`useEffect(() => { ... })`)?",
                                        "options": ["The effect runs only once on mount", "The effect runs after EVERY single render of the component", "The effect never runs", "A compilation error is thrown"],
                                        "correct_index": 1,
                                        "explanation": "Without a dependency array, useEffect executes after initial mount and after every subsequent component update.",
                                        "concept_tested": "useEffect Dependency Rules",
                                        "order_index": 2
                                    },
                                    {
                                        "id": "kc-react-3",
                                        "question": "Why should stable unique IDs be used as keys instead of array indices when rendering dynamic lists?",
                                        "options": ["Keys are required for CSS grid layout", "Array indices prevent React from correctly identifying which items moved, changed, or were deleted", "Indices reduce network transfer speeds", "Keys are sent to the backend server"],
                                        "correct_index": 1,
                                        "explanation": "Using array indices as keys confuses React's reconciliation algorithm during insertions or deletions, leading to UI state bugs.",
                                        "concept_tested": "List Keys and Reconciliation",
                                        "order_index": 3
                                    }
                                ]
                            }
                        ]
                    }
                ]
            }
        ]
    },
    {
        "id": "course-mathematics",
        "title": "Mathematics & Statistics",
        "category": "Mathematics",
        "description": "Discrete mathematics, probability theory, linear algebra, and statistical inference.",
        "icon": "fas fa-square-root-variable",
        "level": "Academic & Engineering",
        "badge": "Analytical Rigor",
        "order_index": 3,
        "subjects": [
            {
                "id": "subj-probability",
                "title": "Probability & Statistics",
                "description": "Random variables, distributions, conditional probability, and Bayesian reasoning.",
                "icon": "fas fa-dice",
                "order_index": 1,
                "modules": [
                    {
                        "id": "mod-bayes",
                        "title": "Conditional Probability",
                        "description": "Bayes' theorem, prior and posterior probability, and evidence updating.",
                        "order_index": 1,
                        "topics": [
                            {
                                "id": "topic-bayes-theorem",
                                "slug": "bayes-theorem-and-conditional-probability",
                                "title": "Bayes' Theorem & Inference",
                                "summary": "Calculate P(A|B) using Prior, Likelihood, and Evidence, and understand base rate fallacies in diagnostic testing.",
                                "est_minutes": 25,
                                "difficulty": "Intermediate",
                                "visual_type": "probability_tree",
                                "visual_data": """                  [Total Population]
                     /          \\
         Has Disease (1%)        No Disease (99%)
             /        \\              /        \\
        Test+ (95%)  Test- (5%)  Test+ (5%)  Test- (95%)
        [True Pos]               [False Pos]""",
                                "content": {
                                    "what_is_it": "Bayes' Theorem is a mathematical formula used for determining conditional probability—the probability of an event occurring given that another event has already occurred. Formula: P(A|B) = [P(B|A) * P(A)] / P(B).",
                                    "why_it_matters": "Bayes' theorem is the mathematical backbone of spam filters (Naive Bayes), medical diagnosis, self-driving car sensor fusion (Kalman filters), and Bayesian A/B testing in modern product engineering.",
                                    "explanations": {
                                        "beginner": {
                                            "summary": "Updating your belief when you encounter new evidence.",
                                            "explanation": "If you look out the window and see dark clouds, your estimate of whether it will rain increases. Bayes' theorem gives you the exact mathematical formula to update your confidence based on how reliable the clue is.",
                                            "analogy": "Detecting smoke: smoke makes fire more likely, but smoke could also come from a toaster.",
                                            "example_code_or_text": "# P(Rain | Clouds) = [P(Clouds | Rain) * P(Rain)] / P(Clouds)\np_rain = 0.2\np_clouds_given_rain = 0.9\np_clouds = 0.3\np_rain_given_clouds = (0.9 * 0.2) / 0.3 # 0.60 or 60%",
                                            "edge_cases": ["Ignoring the base rate P(A) leads to severe misjudgments (Base Rate Fallacy)."]
                                        },
                                        "intermediate": {
                                            "summary": "Deconstructing Prior, Likelihood, Marginal Evidence, and Posterior.",
                                            "explanation": "The components of Bayes' theorem are:\n- P(A): Prior probability (your initial belief before seeing evidence).\n- P(B|A): Likelihood (probability of the evidence given hypothesis A is true).\n- P(B): Marginal probability of the evidence across all possibilities = P(B|A)P(A) + P(B|not A)P(not A).\n- P(A|B): Posterior probability (your updated belief after observing evidence B).",
                                            "analogy": "A detective who has a prime suspect (Prior), finds fingerprints at the scene (Likelihood), and re-evaluates the suspect's guilt (Posterior).",
                                            "example_code_or_text": "def bayes(prior, likelihood, false_positive_rate):\n    p_evidence = (likelihood * prior) + (false_positive_rate * (1 - prior))\n    posterior = (likelihood * prior) / p_evidence\n    return posterior",
                                            "edge_cases": ["When prior probability is extremely small, even a 99% accurate test will produce more false positives than true positives."]
                                        },
                                        "advanced": {
                                            "summary": "Continuous Bayesian inference and Conjugate Priors.",
                                            "explanation": "In continuous Bayesian inference, parameters theta follow a probability density function p(theta). The posterior distribution p(theta|X) is proportional to the likelihood p(X|theta) times the prior p(theta). When the prior and posterior belong to the same probability family, the prior is called a Conjugate Prior (e.g. Beta prior is conjugate to Binomial likelihood; Gaussian prior is conjugate to Gaussian likelihood).",
                                            "analogy": "A clay model being smoothly reshaped each time a new photograph of the subject arrives from a different angle.",
                                            "example_code_or_text": "# Beta-Binomial Updating:\n# Prior: Beta(alpha, beta)\n# Observed: k successes in n trials\n# Posterior: Beta(alpha + k, beta + n - k)",
                                            "edge_cases": ["Intractable denominator integral in complex models resolved using Markov Chain Monte Carlo (MCMC)."]
                                        }
                                    },
                                    "worked_example": {
                                        "problem": "A rare disease affects 1% of the population (P(D)=0.01). A medical test is 95% accurate (True positive rate P(T+|D)=0.95), but has a 5% false positive rate (P(T+|no D)=0.05). If a random patient tests positive, what is the probability they actually have the disease?",
                                        "steps": [
                                            "Step 1: Identify given probabilities: P(D) = 0.01, P(no D) = 0.99. P(T+|D) = 0.95. P(T+|no D) = 0.05.",
                                            "Step 2: Calculate total probability of testing positive P(T+):",
                                            "P(T+) = P(T+|D)*P(D) + P(T+|no D)*P(no D) = (0.95 * 0.01) + (0.05 * 0.99) = 0.0095 + 0.0495 = 0.0590.",
                                            "Step 3: Apply Bayes' formula: P(D|T+) = [P(T+|D) * P(D)] / P(T+).",
                                            "Step 4: Compute: P(D|T+) = 0.0095 / 0.0590 = 0.1610 (Approx 16.1%).",
                                            "Step 5 (Interpretation): Even with a 95% accurate test, because the disease is rare, a positive test means only a 16.1% chance of having the disease! (Base Rate Fallacy illustrated)."
                                        ]
                                    },
                                    "visual_component": {
                                        "title": "Bayesian Population Tree",
                                        "description": "Visualizing how rare diseases yield false positives outnumbering true positives.",
                                        "render_type": "ascii_diagram"
                                    },
                                    "try_it_yourself": {
                                        "prompt": "If the disease prevalence P(D) increases from 1% to 50% (e.g. patients in a specialized hospital ward), will P(D|T+) increase or decrease?",
                                        "hint": "Look at the formula: the prior P(D) in the numerator is now 50 times larger.",
                                        "solution": "It will dramatically increase! When the prior baseline is 50%, a 95% accurate test results in P(D|T+) = 95%."
                                    },
                                    "key_takeaways": [
                                        "Bayes' theorem updates probability estimates based on observed evidence.",
                                        "P(A|B) depends critically on the prior probability P(A).",
                                        "Ignoring the base rate is a common cognitive and statistical error.",
                                        "In machine learning, Bayes' theorem underpins classification and parameter estimation."
                                    ]
                                },
                                "knowledge_checks": [
                                    {
                                        "id": "kc-bayes-1",
                                        "question": "In the formula P(A|B) = [P(B|A) * P(A)] / P(B), what is P(A) called?",
                                        "options": ["Posterior probability", "Prior probability", "Likelihood", "Marginal evidence"],
                                        "correct_index": 1,
                                        "explanation": "P(A) is the Prior probability—our initial belief about hypothesis A before considering any new evidence B.",
                                        "concept_tested": "Bayesian Terminology",
                                        "order_index": 1
                                    },
                                    {
                                        "id": "kc-bayes-2",
                                        "question": "Why does a medical test with 95% sensitivity often produce low true probabilities when testing for an extremely rare condition?",
                                        "options": ["The test equipment is broken", "Because false positives from the large healthy majority outnumber true positives from the tiny sick minority", "Because probabilities cannot be divided", "Because Bayes' theorem only applies to coin flips"],
                                        "correct_index": 1,
                                        "explanation": "When 99.9% of people are healthy, even a small 1% or 5% false positive rate generates a much larger raw number of positive test results than the tiny sick fraction.",
                                        "concept_tested": "Base Rate Fallacy",
                                        "order_index": 2
                                    },
                                    {
                                        "id": "kc-bayes-3",
                                        "question": "What independence assumption does a 'Naive Bayes' classifier make across input features?",
                                        "options": ["All features are completely dependent on each other", "All features are conditionally independent given the class label", "The class label is independent of all features", "There are zero features in the dataset"],
                                        "correct_index": 1,
                                        "explanation": "Naive Bayes is called 'naive' specifically because it simplifies computation by assuming all features are conditionally independent given the class label.",
                                        "concept_tested": "Naive Bayes Assumption",
                                        "order_index": 3
                                    }
                                ]
                            }
                        ]
                    }
                ]
            }
        ]
    },
    {
        "id": "course-electronics",
        "title": "Electronics & Hardware Systems",
        "category": "Electronics",
        "description": "Digital logic, computer architecture, microcontrollers, and circuit analysis.",
        "icon": "fas fa-bolt",
        "level": "Engineering",
        "badge": "Hardware Core",
        "order_index": 4,
        "subjects": [
            {
                "id": "subj-digital-logic",
                "title": "Digital Logic & Circuits",
                "description": "Combinational gates, sequential circuits, latches, flip-flops, and counters.",
                "icon": "fas fa-microchip",
                "order_index": 1,
                "modules": [
                    {
                        "id": "mod-sequential-logic",
                        "title": "Sequential Logic",
                        "description": "Memory elements, clock triggers, and state machines.",
                        "order_index": 1,
                        "topics": [
                            {
                                "id": "topic-flip-flops",
                                "slug": "flip-flops-and-sequential-logic",
                                "title": "Flip-Flops: SR, D, JK & T",
                                "summary": "Distinguish latches from clocked flip-flops, master edge-triggering, and analyze D and JK flip-flop state transitions.",
                                "est_minutes": 25,
                                "difficulty": "Intermediate",
                                "visual_type": "circuit_diagram",
                                "visual_data": """         +--------------+
D (Data) |              | Q (Output)
-------->|      D       |--------->
         |  Flip-Flop   |
CLK --->>|              | _
(Clock)  +--------------+ Q (Inverted)""",
                                "content": {
                                    "what_is_it": "A Flip-Flop is a bistable multivibrator circuit capable of serving as a 1-bit memory cell. Unlike combinational logic gates whose outputs depend solely on current inputs, sequential circuits like flip-flops have memory—their output depends on current inputs AND prior state.",
                                    "why_it_matters": "Flip-flops are the elementary memory cells of modern microprocessors. CPU registers, cache memories, program counters, and pipeline staging buffers are entirely built from interconnected flip-flops.",
                                    "explanations": {
                                        "beginner": {
                                            "summary": "A 1-bit memory switch that changes only on a clock click.",
                                            "explanation": "A light switch stays in the ON or OFF position until someone flips it. A Flip-Flop does the same with binary electricity (1 or 0). But unlike a latch which can change anytime, a Flip-Flop only updates at the exact instant the master clock pulses (tick).",
                                            "analogy": "A photographer who only takes a snapshot when the shutter clicks.",
                                            "example_code_or_text": "# D Flip-Flop behavioral model:\n# On clock positive edge: Q becomes equal to D\ndef d_flip_flop(clock_edge, d_input, current_q):\n    if clock_edge == 'rising':\n        return d_input\n    return current_q",
                                            "edge_cases": ["Metastability occurs if input D changes too close to the clock edge (violating setup/hold time)."]
                                        },
                                        "intermediate": {
                                            "summary": "Edge-triggering vs level-triggering and the primary flip-flop families.",
                                            "explanation": "Latches are level-sensitive (transparent whenever enable is HIGH), while Flip-Flops are edge-triggered (samples only on transition 0->1 or 1->0).\n- D (Data) Flip-Flop: Next Q = D. Simplest and most widely used register cell.\n- JK Flip-Flop: Eliminates the invalid state of SR latch. J=1, K=0 sets Q=1; J=0, K=1 resets Q=0; J=1, K=1 toggles Q.\n- T (Toggle) Flip-Flop: T=0 holds state; T=1 toggles state on each clock tick.",
                                            "analogy": "A revolving door that allows only one person through per whistle blow.",
                                            "example_code_or_text": "// Verilog D Flip-Flop with asynchronous reset\nalways @(posedge clk or posedge rst) begin\n    if (rst)\n        q <= 1'b0;\n    else\n        q <= d;\nend",
                                            "edge_cases": ["Setup time (T_setup): minimum time input must remain stable BEFORE clock edge.", "Hold time (T_hold): minimum time input must remain stable AFTER clock edge."]
                                        },
                                        "advanced": {
                                            "summary": "Metastability, MTBF, and synchronizer chain design.",
                                            "explanation": "When asynchronous signals cross clock domains, setup or hold times will inevitably be violated. The internal bistable feedback gets stuck in an intermediate voltage between logic 0 and logic 1. This condition is Metastability. Engineers calculate Mean Time Between Failures (MTBF) and use multi-stage synchronizer flip-flop chains to allow metastable voltages to resolve deterministically before being sampled.",
                                            "analogy": "A coin landing balanced on its narrow edge before eventually tipping to heads or tails.",
                                            "example_code_or_text": "// Two-flop synchronizer in Verilog\nalways @(posedge clk) begin\n    sync_stage1 <= async_input;\n    sync_output <= sync_stage1;\nend",
                                            "edge_cases": ["Clock skew between distant registers causing hold time violations that cannot be fixed by lowering clock frequency."]
                                        }
                                    },
                                    "worked_example": {
                                        "problem": "Trace the output Q of a positive-edge triggered D Flip-Flop starting at Q=0 across 4 clock cycles with D values: Cycle 1: D=1, Cycle 2: D=0, Cycle 3: D=0, Cycle 4: D=1.",
                                        "steps": [
                                            "Step 1: Initial state: Q = 0.",
                                            "Step 2 (Clock Edge 1): D is 1 at rising edge. Output Q updates to 1.",
                                            "Step 3 (Clock Edge 2): D is 0 at rising edge. Output Q updates to 0.",
                                            "Step 4 (Clock Edge 3): D is 0 at rising edge. Output Q remains 0.",
                                            "Step 5 (Clock Edge 4): D is 1 at rising edge. Output Q updates to 1.",
                                            "Step 6 (Summary): Output sequence at clock edges is: [1, 0, 0, 1]. Notice Q exactly delays input D by 1 clock cycle."
                                        ]
                                    },
                                    "visual_component": {
                                        "title": "D Flip-Flop Circuit & Timing",
                                        "description": "Visualizing clock pulse edge triggering and state retention.",
                                        "render_type": "ascii_diagram"
                                    },
                                    "try_it_yourself": {
                                        "prompt": "If you connect the inverted output Q_bar of a D Flip-Flop back into its own D input (D = Q_bar), how will the circuit behave on each clock edge?",
                                        "hint": "If Q is 0, Q_bar is 1, so D receives 1. What happens on the next clock pulse?",
                                        "solution": "It toggles on every single clock edge! This creates a T (Toggle) flip-flop, which divides the clock frequency by exactly 2 (a frequency divider)."
                                    },
                                    "key_takeaways": [
                                        "Flip-flops store 1 bit of memory and change state on clock edges.",
                                        "A D Flip-Flop copies input D to output Q on the active clock transition.",
                                        "JK Flip-Flops provide Set, Reset, Hold, and Toggle functionality without invalid states.",
                                        "Setup and hold times must be honored to avoid non-deterministic metastability."
                                    ]
                                },
                                "knowledge_checks": [
                                    {
                                        "id": "kc-ff-1",
                                        "question": "What is the critical functional difference between a latch and an edge-triggered flip-flop?",
                                        "options": ["Latches store 8 bits while flip-flops store 1 bit", "Latches are level-sensitive (transparent while enable is high), whereas flip-flops change state only on clock edges", "Flip-flops consume zero power", "Latches do not use transistors"],
                                        "correct_index": 1,
                                        "explanation": "Latches remain transparent and continuously pass inputs while the enable signal is active, whereas flip-flops sample and lock data strictly on the instantaneous rising or falling edge.",
                                        "concept_tested": "Latch vs Flip-Flop",
                                        "order_index": 1
                                    },
                                    {
                                        "id": "kc-ff-2",
                                        "question": "In a JK Flip-Flop, what happens to the output Q when both inputs J = 1 and K = 1 at the active clock edge?",
                                        "options": ["Output stays unchanged", "Output is forced to 0", "Output toggles to the opposite state", "The circuit burns out"],
                                        "correct_index": 2,
                                        "explanation": "When J=1 and K=1, the JK flip-flop toggles: if Q was 0 it becomes 1; if Q was 1 it becomes 0.",
                                        "concept_tested": "JK Truth Table",
                                        "order_index": 2
                                    },
                                    {
                                        "id": "kc-ff-3",
                                        "question": "What happens if the data input D changes right at the clock edge, violating setup and hold timing requirements?",
                                        "options": ["The output enters an indeterminate metastable state", "The clock speed doubles automatically", "The circuit becomes combinational", "The value becomes permanently locked to 1"],
                                        "correct_index": 0,
                                        "explanation": "Violating setup or hold times causes metastability, where internal voltages hover between valid logic levels for an unpredictable duration.",
                                        "concept_tested": "Metastability",
                                        "order_index": 3
                                    }
                                ]
                            }
                        ]
                    }
                ]
            }
        ]
    },
    {
        "id": "course-aptitude",
        "title": "Aptitude & Logical Reasoning",
        "category": "Aptitude",
        "description": "Quantitative analysis, logical problem solving, data interpretation, and placement test preparation.",
        "icon": "fas fa-calculator",
        "level": "All Levels",
        "badge": "Competitive Prep",
        "order_index": 5,
        "subjects": [
            {
                "id": "subj-quant",
                "title": "Quantitative Aptitude",
                "description": "Arithmetic foundations, ratios, percentages, time & distance, and time & work.",
                "icon": "fas fa-stopwatch",
                "order_index": 1,
                "modules": [
                    {
                        "id": "mod-time-work",
                        "title": "Arithmetic: Work & Rates",
                        "description": "Unitary methods, efficiency ratios, and collaborative work problems.",
                        "order_index": 1,
                        "topics": [
                            {
                                "id": "topic-time-and-work",
                                "slug": "time-and-work-problems",
                                "title": "Time and Work: The LCM Method",
                                "summary": "Solve complex collaborative work, alternating days, and pipes & cisterns problems using the Total Units LCM approach.",
                                "est_minutes": 20,
                                "difficulty": "Beginner",
                                "visual_type": "progress_diagram",
                                "visual_data": """Total Work = 30 Units (LCM of 10 and 15)
Person A: 3 units/day [■■■]
Person B: 2 units/day [■■]
Together: 5 units/day [■■■■■]
Days needed = 30 / 5 = 6 Days""",
                                "content": {
                                    "what_is_it": "Time and Work is an essential quantitative topic based on the principle that Work Done = Efficiency (Rate of Work) * Time Taken. If a person completes a task in D days, their 1-day efficiency is 1/D of the total task.",
                                    "why_it_matters": "Time and work questions appear in almost every engineering placement exam, civil service test, and technical company aptitude screening. The LCM method transforms difficult fraction arithmetic into simple integer additions.",
                                    "explanations": {
                                        "beginner": {
                                            "summary": "Break work down into daily units rather than dealing with fractions.",
                                            "explanation": "If Alice can paint a fence in 10 days and Bob can paint it in 15 days, don't struggle with 1/10 + 1/15. Pick a number that both 10 and 15 divide into easily (like 30 planks). Alice paints 3 planks a day, Bob paints 2. Together they paint 5 planks a day.",
                                            "analogy": "Building a Lego castle with 30 bricks: two builders snapping pieces together side by side.",
                                            "example_code_or_text": "# Basic formula:\n# Total Work = LCM(days_a, days_b)\n# Rate_A = Work / days_a\n# Rate_B = Work / days_b\n# Days_together = Work / (Rate_A + Rate_B)",
                                            "edge_cases": ["Negative work: a leak in a tank emptying water is treated as negative efficiency."]
                                        },
                                        "intermediate": {
                                            "summary": "Mastering the LCM Method for multi-person and leaving-work problems.",
                                            "explanation": "Steps in the LCM Method:\n1. Find LCM of all given time periods to define 'Total Work Units'.\n2. Divide Total Work by each individual's time to get their 'Units per Day' (efficiency).\n3. Sum the efficiencies for combined work.\n4. If a worker leaves halfway, calculate work done before they left, subtract from total, and divide remainder by remaining workers' rate.",
                                            "analogy": "A catering team preparing 60 sandwich platters: Chef A makes 6 per hour, Chef B makes 4 per hour.",
                                            "example_code_or_text": "def time_to_complete(days_a, days_b):\n    import math\n    lcm_work = (days_a * days_b) // math.gcd(days_a, days_b)\n    rate_a = lcm_work // days_a\n    rate_b = lcm_work // days_b\n    return lcm_work / (rate_a + rate_b)",
                                            "edge_cases": ["Alternating days: where Person A works on Day 1, Person B on Day 2; group into 2-day cycles."]
                                        },
                                        "advanced": {
                                            "summary": "Man-Days equivalence and efficiency ratio transformations.",
                                            "explanation": "The Universal Work Formula relates workers (M), days (D), hours/day (H), efficiency (E), and work completed (W):\n(M1 * D1 * H1 * E1) / W1 = (M2 * D2 * H2 * E2) / W2.\nWhen efficiency ratios are given (e.g., 'A is 60% more efficient than B'), express efficiencies directly: E_A = 1.6 * E_B and solve with substitution.",
                                            "analogy": "Scaling a software development team: 10 senior developers working 6 hours vs 15 junior developers working 8 hours.",
                                            "example_code_or_text": "# M1 * D1 / W1 = M2 * D2 / W2\n# 12 men can do 1 work in 8 days -> (12 * 8) = 96 man-days\n# Days for 16 men = 96 / 16 = 6 days",
                                            "edge_cases": ["Non-linear productivity drops from team communication overhead (Brooks's Law)."]
                                        }
                                    },
                                    "worked_example": {
                                        "problem": "Person A can do a piece of work in 12 days, and Person B can do it in 18 days. They work together for 4 days, and then A leaves. How many more days will B take to finish the remaining work alone?",
                                        "steps": [
                                            "Step 1: Find Total Work = LCM(12, 18) = 36 units.",
                                            "Step 2: Efficiency of A = 36 / 12 = 3 units/day. Efficiency of B = 36 / 18 = 2 units/day.",
                                            "Step 3: Combined efficiency of (A + B) = 3 + 2 = 5 units/day.",
                                            "Step 4: Work done in first 4 days together = 4 days * 5 units/day = 20 units.",
                                            "Step 5: Remaining work = 36 - 20 = 16 units.",
                                            "Step 6: Time for B alone to complete remainder = Remaining Work / Rate of B = 16 / 2 = 8 days.",
                                            "Step 7: B will take 8 additional days to finish the job."
                                        ]
                                    },
                                    "visual_component": {
                                        "title": "LCM Unit Allocation Chart",
                                        "description": "Visualizing work completion using integer block units.",
                                        "render_type": "ascii_diagram"
                                    },
                                    "try_it_yourself": {
                                        "prompt": "If Pipe A fills a tank in 6 hours and Pipe B empties the full tank in 9 hours, how long will it take to fill the tank if both pipes are opened simultaneously?",
                                        "hint": "Pipe A has positive rate (+), Pipe B has negative rate (-). Find LCM of 6 and 9.",
                                        "solution": "LCM(6, 9) = 18 units. Pipe A = +3 units/hr, Pipe B = -2 units/hr. Net rate = +1 unit/hr. Time = 18 / 1 = 18 hours!"
                                    },
                                    "key_takeaways": [
                                        "Total Work = Efficiency * Time.",
                                        "Using the LCM of individual times converts fractional arithmetic into simple whole units.",
                                        "Negative work (leaks, drains) subtracts directly from net efficiency.",
                                        "The formula (M1 * D1) / W1 = (M2 * D2) / W2 solves multi-worker variations quickly."
                                    ]
                                },
                                "knowledge_checks": [
                                    {
                                        "id": "kc-tw-1",
                                        "question": "If Person A can finish a job in 20 days and Person B in 30 days, how many days will they take working together?",
                                        "options": ["25 days", "12 days", "10 days", "15 days"],
                                        "correct_index": 1,
                                        "explanation": "LCM(20, 30) = 60 units. Rate A = 3 units/day, Rate B = 2 units/day. Combined rate = 5 units/day. Time = 60 / 5 = 12 days.",
                                        "concept_tested": "Combined Work",
                                        "order_index": 1
                                    },
                                    {
                                        "id": "kc-tw-2",
                                        "question": "If A is twice as efficient as B, and B alone takes 18 days to complete a task, how long will A alone take?",
                                        "options": ["36 days", "9 days", "12 days", "6 days"],
                                        "correct_index": 1,
                                        "explanation": "Efficiency is inversely proportional to time taken. If A is twice as fast, A takes half the time: 18 / 2 = 9 days.",
                                        "concept_tested": "Efficiency Proportions",
                                        "order_index": 2
                                    },
                                    {
                                        "id": "kc-tw-3",
                                        "question": "If 10 workers can build a wall in 6 days, how many workers are needed to build the same wall in 2 days?",
                                        "options": ["20 workers", "30 workers", "40 workers", "15 workers"],
                                        "correct_index": 1,
                                        "explanation": "Total worker-days required = 10 * 6 = 60 worker-days. To complete in 2 days: 60 / 2 = 30 workers.",
                                        "concept_tested": "Worker-Days Product",
                                        "order_index": 3
                                    }
                                ]
                            }
                        ]
                    }
                ]
            }
        ]
    },
    {
        "id": "course-english",
        "title": "Professional Communication",
        "category": "English",
        "description": "Technical writing, business grammar, concise documentation, and interview rhetoric.",
        "icon": "fas fa-pen-fancy",
        "level": "Professional",
        "badge": "Workplace Skills",
        "order_index": 6,
        "subjects": [
            {
                "id": "subj-grammar",
                "title": "Technical Grammar & Style",
                "description": "Active voice, conciseness, avoiding ambiguity, and professional email etiquette.",
                "icon": "fas fa-spell-check",
                "order_index": 1,
                "modules": [
                    {
                        "id": "mod-active-voice",
                        "title": "Clarity & Voice in Writing",
                        "description": "Using active vs passive voice effectively in engineering documentation and resumes.",
                        "order_index": 1,
                        "topics": [
                            {
                                "id": "topic-active-voice",
                                "slug": "active-vs-passive-voice-in-technical-writing",
                                "title": "Active Voice in Technical Writing",
                                "summary": "Transform sluggish passive sentences into crisp, direct action statements for engineering specs and resume bullet points.",
                                "est_minutes": 15,
                                "difficulty": "Beginner",
                                "visual_type": "comparison_diagram",
                                "visual_data": """[PASSIVE]: The database was optimized by the backend team. (Sluggish, 8 words)
               ↓ Transformed into Active Voice
[ACTIVE]:  The backend team optimized the database. (Direct, 6 words)""",
                                "content": {
                                    "what_is_it": "In the active voice, the subject of the sentence performs the action expressed by the verb (Subject -> Verb -> Object). In the passive voice, the subject receives the action (Object -> Verb -> by Subject).",
                                    "why_it_matters": "Passive voice bloats word count, conceals accountability, and makes technical documentation tedious. In resume writing, using strong active verbs ('Architected', 'Reduced latency by 40%') commands authority and ATS clarity.",
                                    "explanations": {
                                        "beginner": {
                                            "summary": "Put the doer of the action at the very front of the sentence.",
                                            "explanation": "Passive: 'A ball was kicked by Sarah.' Active: 'Sarah kicked the ball.' The active sentence is faster to read and immediately highlights who took action.",
                                            "analogy": "Pointing a spotlight on the actor before they take the stage.",
                                            "example_code_or_text": "# Passive vs Active in Resumes:\n# Passive: 'A 25% performance improvement was achieved by me.'\n# Active: 'Engineered a 25% performance improvement across API endpoints.'",
                                            "edge_cases": ["The Zombie Rule: If you can insert 'by zombies' after the verb, the sentence is in the passive voice! ('The code was written [by zombies]')."]
                                        },
                                        "intermediate": {
                                            "summary": "When passive voice is appropriate vs when to avoid it.",
                                            "explanation": "Use Active Voice for: procedures, instructions, resumes, bug reports, and software documentation. Use Passive Voice only when: the actor is unknown ('The server cable was severed overnight') or when the recipient of the action is the deliberate focus ('The victim was rushed to emergency care').",
                                            "analogy": "Directing traffic: active voice signs say 'Yield Here', not 'A yielding action must be performed by drivers'.",
                                            "example_code_or_text": "Before: 'It is recommended by the architecture committee that PostgreSQL be utilized.'\nAfter: 'The architecture committee recommends PostgreSQL.'",
                                            "edge_cases": ["Academic scientific papers historically favored passive voice for perceived objectivity, but modern journals like Nature now mandate active voice."]
                                        },
                                        "advanced": {
                                            "summary": "Syntactic nominalization and sentence rhythm.",
                                            "explanation": "Passive voice frequently pairs with nominalization (turning strong verbs into clunky nouns like 'perform an analysis of' instead of 'analyze', or 'conduct an investigation of' instead of 'investigate'). Technical style guides (Google Developer Documentation Guide, Chicago Manual of Style) mandate eliminating nominalizations and passive constructions to maximize cognitive reading efficiency.",
                                            "analogy": "Trimming excess fat from an engine so every stroke delivers direct horsepower.",
                                            "example_code_or_text": "Nominalized: 'We conducted an implementation of caching.'\nCrisp: 'We implemented caching.'",
                                            "edge_cases": ["Security disclosures where actor attribution must remain anonymous until investigation concludes."]
                                        }
                                    },
                                    "worked_example": {
                                        "problem": "Convert the following passive engineering sentence into crisp active voice: 'The authentication microservice was refactored by our team, and response latency was decreased by 35%.'",
                                        "steps": [
                                            "Step 1: Identify the actor: 'our team'.",
                                            "Step 2: Identify the actions: 'refactored' and 'decreased'.",
                                            "Step 3: Place actor first: 'Our team refactored the authentication microservice...'",
                                            "Step 4: Connect the second clause with a direct active verb: '...and decreased response latency by 35%.'",
                                            "Step 5 (Final Active Version): 'Our team refactored the authentication microservice and reduced response latency by 35%.' (Direct, engaging, and confident)."
                                        ]
                                    },
                                    "visual_component": {
                                        "title": "Active vs Passive Voice Syntax Flow",
                                        "description": "Visualizing cognitive parsing speed between actor-first vs object-first grammar.",
                                        "render_type": "ascii_diagram"
                                    },
                                    "try_it_yourself": {
                                        "prompt": "Test this sentence with the Zombie Rule: 'The API documentation was updated last Tuesday.' Is it active or passive?",
                                        "hint": "Try appending 'by zombies' after the verb 'updated'. Does it make grammatical sense?",
                                        "solution": "'The API documentation was updated [by zombies] last Tuesday.' It works! Therefore, the sentence is in the PASSIVE voice."
                                    },
                                    "key_takeaways": [
                                        "Active voice places the actor before the verb (Actor -> Action -> Recipient).",
                                        "Active voice is shorter, more direct, and easier to comprehend.",
                                        "Resume bullet points should always begin with strong active verbs.",
                                        "Use the 'by zombies' test to instantly diagnose passive constructions."
                                    ]
                                },
                                "knowledge_checks": [
                                    {
                                        "id": "kc-eng-1",
                                        "question": "Which of the following sentences is written in the ACTIVE voice?",
                                        "options": ["The pull request was reviewed by the tech lead", "The tech lead reviewed the pull request", "A new bug was reported by the QA team", "Errors were caught by the automated pipeline"],
                                        "correct_index": 1,
                                        "explanation": "'The tech lead reviewed the pull request' is active because the subject ('tech lead') performs the action ('reviewed').",
                                        "concept_tested": "Active Voice Recognition",
                                        "order_index": 1
                                    },
                                    {
                                        "id": "kc-eng-2",
                                        "question": "What is the 'Zombie Rule' used for in English grammar checking?",
                                        "options": ["To identify spelling errors in technical documents", "To detect passive voice by seeing if 'by zombies' can be grammatically added after the verb", "To test whether an email has a professional closing", "To check if a resume uses too many buzzwords"],
                                        "correct_index": 1,
                                        "explanation": "If you can add 'by zombies' after the verb and the sentence remains grammatically sound, it is in the passive voice.",
                                        "concept_tested": "The Zombie Test",
                                        "order_index": 2
                                    },
                                    {
                                        "id": "kc-eng-3",
                                        "question": "Why do technical companies and hiring managers prefer active voice verbs in resumes?",
                                        "options": ["Because passive sentences are illegal in employment contracts", "Because active verbs clearly identify candidate ownership and tangible accomplishments", "Because active voice is longer and fills more page space", "Because ATS systems reject all vowel-heavy words"],
                                        "correct_index": 1,
                                        "explanation": "Active verbs (e.g., 'Designed', 'Orchestrated', 'Reduced') emphasize what the candidate personally contributed rather than passive involvement.",
                                        "concept_tested": "Resume Impact",
                                        "order_index": 3
                                    }
                                ]
                            }
                        ]
                    }
                ]
            }
        ]
    },
    {
        "id": "course-professional-skills",
        "title": "Professional Skills & Infrastructure",
        "category": "Professional Skills",
        "description": "Production databases, SQL querying, Git workflows, Docker containerization, and cloud primitives.",
        "icon": "fas fa-database",
        "level": "Industry Ready",
        "badge": "High Demand",
        "order_index": 7,
        "subjects": [
            {
                "id": "subj-databases",
                "title": "Relational Databases & SQL",
                "description": "Schema modeling, relational algebra, indexing, ACID transactions, and query joins.",
                "icon": "fas fa-table",
                "order_index": 1,
                "modules": [
                    {
                        "id": "mod-sql-joins",
                        "title": "Relational Querying: Joins",
                        "description": "INNER, LEFT, RIGHT, and FULL OUTER joins across relational database tables.",
                        "order_index": 1,
                        "topics": [
                            {
                                "id": "topic-sql-joins",
                                "slug": "sql-joins-inner-left-right-outer",
                                "title": "SQL Joins: Combining Relational Data",
                                "summary": "Master INNER, LEFT, RIGHT, and FULL OUTER joins with Venn diagrams, ON clauses, and NULL handling.",
                                "est_minutes": 20,
                                "difficulty": "Intermediate",
                                "visual_type": "venn_diagram",
                                "visual_data": """[Table A: Users]        [Table B: Orders]
     (      (  INNER  )      )
     (      (  JOIN   )      )
     ( LEFT ( MATCHES ) RIGHT)
     ( ONLY (         ) ONLY )
        \\                 /
         FULL OUTER JOIN""",
                                "content": {
                                    "what_is_it": "A SQL JOIN clause is used to combine rows from two or more database tables based on a related column between them, typically matching a Foreign Key in one table to a Primary Key in another.",
                                    "why_it_matters": "Relational databases normalize data into separate tables to eliminate redundancy. Without JOINs, querying connected real-world data (such as finding all orders placed by an active customer) would be impossible.",
                                    "explanations": {
                                        "beginner": {
                                            "summary": "Stitching two related spreadsheets together side by side.",
                                            "explanation": "If Spreadsheet 1 lists Customers (ID, Name) and Spreadsheet 2 lists Orders (OrderID, CustomerID, Amount), a JOIN connects each order line to the corresponding customer name using CustomerID as the bridge.",
                                            "analogy": "Zipper teeth: the left row and right row interlock seamlessly whenever their ID values match.",
                                            "example_code_or_text": "SELECT users.name, orders.amount\nFROM users\nINNER JOIN orders ON users.id = orders.user_id;",
                                            "edge_cases": ["Forgetting the ON condition results in a Cartesian product (CROSS JOIN) pairing every row with every other row!"]
                                        },
                                        "intermediate": {
                                            "summary": "The 4 primary join types and NULL handling.",
                                            "explanation": "- INNER JOIN: Returns only rows where there is a match in BOTH tables.\n- LEFT JOIN (or LEFT OUTER JOIN): Returns ALL rows from the left table, plus matched rows from the right table. If no match exists, NULLs fill the right columns.\n- RIGHT JOIN: Returns ALL rows from the right table, plus matched left rows.\n- FULL OUTER JOIN: Returns all rows when there is a match in EITHER table.",
                                            "analogy": "Inviting guests to a party: INNER JOIN = only people who RSVP'd AND attended; LEFT JOIN = everyone invited, noting with NULL whoever didn't show up.",
                                            "example_code_or_text": "-- Find customers who have NEVER placed any order:\nSELECT users.name\nFROM users\nLEFT JOIN orders ON users.id = orders.user_id\nWHERE orders.id IS NULL;",
                                            "edge_cases": ["Multiple matches on the joined key cause row multiplication (fan-out), distorting SUM() and COUNT() aggregations."]
                                        },
                                        "advanced": {
                                            "summary": "Join execution algorithms in database engines: Nested Loop, Hash Join, and Merge Join.",
                                            "explanation": "Database query optimizers pick physical join operators based on table statistics and indexes:\n1. Nested Loop Join: O(M * N), optimal when one table is tiny or inner table has an index.\n2. Hash Join: Builds an in-memory hash table on the smaller table, then probes it with the larger table in O(M + N) time.\n3. Sort-Merge Join: Sorts both tables by join key (if not already indexed), then scans both in linear lock-step O(M + N).",
                                            "analogy": "Merging two sorted decks of playing cards vs looking up cards in an indexed filing cabinet.",
                                            "example_code_or_text": "EXPLAIN ANALYZE\nSELECT u.name, o.total\nFROM users u\nJOIN orders o ON u.id = o.user_id;",
                                            "edge_cases": ["Hash Join spilling to disk (work_mem exhaustion) when hash table exceeds RAM allocation."]
                                        }
                                    },
                                    "worked_example": {
                                        "problem": "Given table Users [id=1 Alice, id=2 Bob, id=3 Charlie] and Orders [id=101 user_id=1 $50, id=102 user_id=1 $30, id=103 user_id=2 $90]. What is the output of: SELECT users.name, orders.amount FROM users LEFT JOIN orders ON users.id = orders.user_id?",
                                        "steps": [
                                            "Step 1: Process Alice (id=1): Has 2 orders (101 for $50, 102 for $30). Produces 2 rows: (Alice, $50) and (Alice, $30).",
                                            "Step 2: Process Bob (id=2): Has 1 order (103 for $90). Produces 1 row: (Bob, $90).",
                                            "Step 3: Process Charlie (id=3): Has 0 orders. Because it is a LEFT JOIN, Charlie is preserved, and orders.amount becomes NULL: (Charlie, NULL).",
                                            "Step 4: Total rows returned = 4 rows.",
                                            "Step 5 (Key Insight): In an INNER JOIN, Charlie would be completely excluded from the result!"
                                        ]
                                    },
                                    "visual_component": {
                                        "title": "SQL Join Set Relationships",
                                        "description": "Visualizing intersection vs outer set inclusion.",
                                        "render_type": "ascii_diagram"
                                    },
                                    "try_it_yourself": {
                                        "prompt": "If you want to find all products in your catalog that have never been purchased, which join type and WHERE condition should you write?",
                                        "hint": "Start with Products as the left table, join to Sales, and check for missing matches.",
                                        "solution": "Use a LEFT JOIN from Products to Sales, and add: WHERE sales.product_id IS NULL."
                                    },
                                    "key_takeaways": [
                                        "INNER JOIN returns only rows with matches in both tables.",
                                        "LEFT JOIN preserves all rows from the left table, filling unmatched right columns with NULL.",
                                        "Always specify join conditions with the ON clause to prevent accidental Cartesian cross joins.",
                                        "Missing relational matches in an outer join can be filtered using WHERE right_key IS NULL."
                                    ]
                                },
                                "knowledge_checks": [
                                    {
                                        "id": "kc-sql-1",
                                        "question": "Which SQL JOIN returns only the records that have matching values in BOTH tables?",
                                        "options": ["LEFT OUTER JOIN", "INNER JOIN", "FULL OUTER JOIN", "CROSS JOIN"],
                                        "correct_index": 1,
                                        "explanation": "INNER JOIN selects all rows from both tables as long as there is a match between the columns defined in the ON clause.",
                                        "concept_tested": "Inner Join Definition",
                                        "order_index": 1
                                    },
                                    {
                                        "id": "kc-sql-2",
                                        "question": "If a row from the left table has no matching row in the right table during a LEFT JOIN, what value appears in the right table's columns?",
                                        "options": ["0", "An empty string", "NULL", "The row is omitted"],
                                        "correct_index": 2,
                                        "explanation": "In a LEFT JOIN, unmatched right table columns are populated with NULL values.",
                                        "concept_tested": "Left Join NULL Handling",
                                        "order_index": 2
                                    },
                                    {
                                        "id": "kc-sql-3",
                                        "question": "What happens if you execute a SELECT with a JOIN between Table A (10 rows) and Table B (10 rows) but completely omit the ON condition?",
                                        "options": ["A database syntax error is always thrown", "It produces a Cartesian Product (Cross Join) yielding 100 rows", "Only the first 10 rows are returned", "All values become NULL"],
                                        "correct_index": 1,
                                        "explanation": "Without a join predicate condition, SQL pairs every single row in Table A with every single row in Table B, generating 10 * 10 = 100 rows (Cartesian product).",
                                        "concept_tested": "Cartesian Product",
                                        "order_index": 3
                                    }
                                ]
                            }
                        ]
                    }
                ]
            },
            {
                "id": "subj-web-apis",
                "title": "RESTful Web APIs & Backend Integration",
                "description": "API contracts, HTTP methods, status codes, statelessness, and JSON payload handling.",
                "icon": "fas fa-network-wired",
                "order_index": 2,
                "modules": [
                    {
                        "id": "mod-rest-apis",
                        "title": "RESTful Architecture & HTTP Methods",
                        "description": "Resource-oriented routing, idempotent methods, and HTTP status handling.",
                        "order_index": 1,
                        "topics": [
                            {
                                "id": "topic-rest-apis",
                                "slug": "restful-apis-http-methods-and-architecture",
                                "title": "RESTful APIs: HTTP Methods & Status Codes",
                                "summary": "Master client-server REST architecture, statelessness, HTTP request verbs (GET, POST, PUT, DELETE, PATCH), idempotency, and standard status codes.",
                                "est_minutes": 20,
                                "difficulty": "Intermediate",
                                "visual_type": "api_architecture_diagram",
                                "visual_data": """[Client App] ---> HTTP Request: GET /api/v1/users/42  ---> [API Gateway / Server]
             <--- HTTP 200 OK + JSON Body             <--- [Controller / DB]

[Client App] ---> HTTP Request: POST /api/v1/orders   ---> [Payload Validation]
             <--- HTTP 201 Created + Resource URI     <--- [DB Insert]""",
                                "content": {
                                    "what_is_it": "REST (Representational State Transfer) is an architectural style for distributed hypermedia systems. RESTful APIs use standard HTTP verbs (GET, POST, PUT, PATCH, DELETE) to perform operations on URI-identified resources, exchanging data typically in JSON format.",
                                    "why_it_matters": "Almost every modern frontend application, mobile app, and microservice communicates via RESTful APIs. Designing predictable, standard-compliant endpoints with proper HTTP status codes prevents client-server miscommunication, data corruption, and catastrophic silent failures.",
                                    "explanations": {
                                        "beginner": {
                                            "summary": "Think of a REST API like ordering from a restaurant menu.",
                                            "explanation": "The menu lists specific items by name (URLs/URIs). You place an order using standard actions: GET is asking to see the dish; POST is placing a new order; PUT or PATCH is requesting a recipe modification; DELETE is cancelling your order. The kitchen responds with a clear status code.",
                                            "analogy": "A postal mailing system: the address on the envelope is the URI, the type of mail service is the HTTP verb, and the delivery confirmation slip is the HTTP status code.",
                                            "example_code_or_text": "// Fetching a resource with JavaScript\nfetch('https://api.example.com/v1/users/101')\n  .then(response => {\n    if (!response.ok) throw new Error(`HTTP error ${response.status}`);\n    return response.json();\n  })\n  .then(user => console.log('User loaded:', user.name));",
                                            "edge_cases": ["Sending GET requests with a request body is non-standard and often silently stripped by reverse proxies."]
                                        },
                                        "intermediate": {
                                            "summary": "Idempotency, safe methods, and HTTP status code categories.",
                                            "explanation": "An HTTP method is safe if it does not alter server state (GET, HEAD, OPTIONS). An HTTP method is idempotent if executing it multiple times produces the exact same server state as a single invocation (GET, PUT, DELETE). POST is NOT idempotent because repeated requests create duplicate resources. Status code families indicate outcome: 2xx (Success), 3xx (Redirection), 4xx (Client Error), 5xx (Server Error).",
                                            "analogy": "An elevator button: pressing Floor 5 once sends you to floor 5; pressing Floor 5 twenty times still leaves you at Floor 5 (idempotent). But inserting cash into a vending machine repeatedly consumes money each time (non-idempotent).",
                                            "example_code_or_text": "// Idempotent PUT vs non-idempotent POST\nPUT /api/v1/users/42      // Sets user 42 state (Idempotent)\nPOST /api/v1/users         // Creates a new user record each time (Non-idempotent)",
                                            "edge_cases": ["Using 200 OK for error responses ({'error': 'invalid token'}) prevents client libraries and caching proxies from detecting failures."]
                                        },
                                        "advanced": {
                                            "summary": "Statelessness, content negotiation, pagination, and rate limiting.",
                                            "explanation": "REST requires statelessness: each request must contain all context and authentication necessary to process it (e.g. Bearer JWT tokens in Authorization headers). Large collection queries must support cursor-based or offset pagination to bound server memory. Header negotiation (Accept, Content-Type) allows clients and servers to agree on data serialization.",
                                            "analogy": "A toll booth: each car pays with a prepaid transponder or cash independently; the attendant doesn't need to remember which city you started your drive in.",
                                            "example_code_or_text": "HTTP/1.1 201 Created\nLocation: /api/v1/orders/884\nContent-Type: application/json\nX-RateLimit-Remaining: 99\n\n{\"id\": 884, \"status\": \"confirmed\", \"total\": 49.99}",
                                            "edge_cases": ["Offset pagination (`LIMIT 50 OFFSET 100000`) becomes unacceptably slow on large tables; keyset/cursor pagination should be used instead."]
                                        }
                                    },
                                    "worked_example": {
                                        "problem": "Design endpoints and status codes for a blog platform supporting: viewing an article, publishing a new post, updating title, and handling not-found articles.",
                                        "steps": [
                                            "Step 1: Read article: `GET /api/v1/articles/{id}` -> returns `200 OK` with JSON article object.",
                                            "Step 2: Article not found: `GET /api/v1/articles/999` -> returns `404 Not Found` with `{ 'error': 'Article not found' }`.",
                                            "Step 3: Publish new article: `POST /api/v1/articles` with `{ 'title': '...', 'body': '...' }` -> returns `201 Created` with `Location: /api/v1/articles/{new_id}`.",
                                            "Step 4: Update article: `PATCH /api/v1/articles/{id}` with `{ 'title': 'Updated Title' }` -> returns `200 OK`."
                                        ]
                                    },
                                    "visual_component": {
                                        "title": "HTTP Status Code Reference Matrix",
                                        "description": "Visualizing 2xx, 4xx, and 5xx standard status ranges.",
                                        "render_type": "api_architecture_diagram"
                                    },
                                    "try_it_yourself": {
                                        "prompt": "If a client attempts to delete a resource that does not exist at `/api/v1/users/9999`, which status code should the API return: 200 OK, 404 Not Found, or 500 Internal Error?",
                                        "hint": "4xx status codes are designated for client errors indicating the target resource was missing or invalid.",
                                        "solution": "404 Not Found! (Alternatively, some idempotent designs return 204 No Content if the desired post-condition that the resource is gone has been met, but 404 is standard when notifying the client the target ID did not exist)."
                                    },
                                    "key_takeaways": [
                                        "GET retrieves data safely without mutating server state.",
                                        "POST creates new resources and is NOT idempotent.",
                                        "PUT replaces a resource, while PATCH applies partial updates.",
                                        "HTTP status codes communicate semantic outcomes: 200 (OK), 201 (Created), 400 (Bad Request), 401 (Unauthorized), 404 (Not Found), 500 (Internal Server Error)."
                                    ]
                                },
                                "knowledge_checks": [
                                    {
                                        "id": "kc-rest-1",
                                        "question": "Which HTTP method is considered idempotent?",
                                        "options": ["POST", "PUT", "PATCH (when appending)", "CONNECT"],
                                        "correct_index": 1,
                                        "explanation": "PUT is idempotent: sending the exact same PUT payload multiple times results in the same resource state as sending it once.",
                                        "concept_tested": "HTTP Method Idempotency",
                                        "order_index": 1
                                    },
                                    {
                                        "id": "kc-rest-2",
                                        "question": "What is the standard HTTP status code returned when a new resource is successfully created via POST?",
                                        "options": ["200 OK", "201 Created", "204 No Content", "302 Found"],
                                        "correct_index": 1,
                                        "explanation": "HTTP 201 Created indicates that the request has succeeded and led to the creation of a new resource.",
                                        "concept_tested": "HTTP 201 Created Status",
                                        "order_index": 2
                                    },
                                    {
                                        "id": "kc-rest-3",
                                        "question": "Why is client-server statelessness a core requirement of REST architecture?",
                                        "options": ["It prevents any database from being used", "It allows requests to be processed by any server instance without shared session state, maximizing scalability", "It eliminates the need for HTTP status codes", "It forces all data to be stored in URL parameters"],
                                        "correct_index": 1,
                                        "explanation": "Statelessness ensures each request contains all required information, allowing load balancers to route requests to any server node without session affinity locks.",
                                        "concept_tested": "Statelessness and Scalability",
                                        "order_index": 3
                                    }
                                ]
                            }
                        ]
                    }
                ]
            }
        ]
    }
]

# Merge Milestone 4.5 Expanded Learning Catalog
try:
    from services.study_center.expanded_catalog import EXPANDED_COURSES_DATA
    for _exp in EXPANDED_COURSES_DATA:
        _cid = _exp.get("course_id")
        _sb = _exp.get("subject")
        for _c in SEED_COURSES:
            if _c["id"] == _cid and _sb:
                if not any(s["id"] == _sb["id"] for s in _c.get("subjects", [])):
                    _c["subjects"].append(_sb)
                break
except Exception as _err:
    pass
