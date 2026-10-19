"""
Expanded Educational Catalog for Universal Study Center (Milestone 4.5).
Provides verified, deep curriculum content across core engineering disciplines:
1. Computer Networks: OSI 7-Layer Model & TCP/IP Suite
2. DBMS: ACID Properties & Distributed Transactions
3. Version Control: Git Branching & Merge Conflict Resolution
4. Asynchronous Runtimes: Node.js Event Loop & Libuv Architecture
5. Machine Learning: Logistic Regression & Classification Metrics
6. Data Science: Pandas DataFrames & Data Wrangling
7. Linear Algebra: Matrices & Linear Transformations
8. Quantitative Aptitude: Percentages, Profit & Loss (Multiplier Method)
9. Professional Communication: STAR Behavioral Interview Methodology

Conforms strictly to the canonical 10-step educational framework:
- What is this?
- Why does it matter?
- Progressive Explanations (Beginner, Intermediate, Advanced)
- Concept Examples
- Visual Diagrams (ASCII/Text representations)
- Worked Step-by-Step Examples
- Try It Yourself (with interactive hints & solutions)
- Key Takeaways & Common Pitfalls
- 3-4 Knowledge Checks with rich educational explanations
- Clear Practice and Quiz linkages
"""

from typing import List, Dict, Any

EXPANDED_COURSES_DATA: List[Dict[str, Any]] = [
    # -------------------------------------------------------------------------
    # 1. Computer Networks (Added to B.Tech / CS Core)
    # -------------------------------------------------------------------------
    {
        "course_id": "course-btech-cs",
        "subject": {
            "id": "subj-networks",
            "title": "Computer Networks & Internet Protocols",
            "description": "Architectures, layer models, protocol stacks, packet routing, and transport-layer delivery guarantees.",
            "icon": "fas fa-network-wired",
            "order_index": 4,
            "modules": [
                {
                    "id": "mod-tcpip",
                    "title": "Network Architecture & Layering",
                    "description": "OSI 7-layer reference model, TCP/IP 4-layer architecture, encapsulation, and packet routing.",
                    "order_index": 1,
                    "topics": [
                        {
                            "id": "topic-osi-tcpip",
                            "slug": "osi-model-and-tcpip-protocol-suite",
                            "title": "OSI Model & TCP/IP Protocol Suite",
                            "summary": "Master the 7-layer OSI reference model and 4-layer TCP/IP protocol suite, data encapsulation, ports, and packet delivery.",
                            "est_minutes": 25,
                            "difficulty": "Intermediate",
                            "visual_type": "network_layers",
                            "visual_data": """[Application] HTTP, DNS, SSH, TLS      (Layer 7/Application)
     ↓ Encapsulation (Data + Header)
[Transport]   TCP (Ports, SEQ, ACK) / UDP (Layer 4/Transport) -> Segments
     ↓ Add IP Header (Src IP, Dst IP)
[Network]     IP, ICMP, Routing           (Layer 3/Network)   -> Packets
     ↓ Add MAC Header (Src MAC, Dst MAC)
[Data Link]   Ethernet, Wi-Fi, Switches   (Layer 2/Data Link) -> Frames
     ↓ Physical Transmission
[Physical]    Bits, Radio Waves, Copper   (Layer 1/Physical)  -> Bits""",
                            "content": {
                                "what_is_it": "The Open Systems Interconnection (OSI) model is a conceptual 7-layer framework dividing telecommunications into discrete functional tiers. The TCP/IP model is its pragmatic 4-layer production implementation governing the global Internet (Application, Transport, Internet, Network Access).",
                                "why_it_matters": "Understanding network layers enables software engineers to debug connection timeouts, optimize socket throughput, configure load balancers, secure TLS terminations, and comprehend how packets traverse distributed systems.",
                                "explanations": {
                                    "beginner": {
                                        "summary": "Think of sending a letter through the postal service.",
                                        "explanation": "You write a letter (Application), place it in an envelope with an address (Transport & Network headers), hand it to a postal truck (Data Link), and wheels move over physical roads (Physical layer). At each stage, the delivery vehicle only cares about its specific label, not the contents inside.",
                                        "analogy": "Russian nesting dolls: each layer wraps the payload with its own specialized header metadata.",
                                        "example_code_or_text": "Browser requests: https://api.resume.ai/users\n1. DNS resolves domain to 104.21.5.12 (Network)\n2. TCP 3-way handshake SYN -> SYN-ACK -> ACK establishes port 443 socket (Transport)\n3. TLS handshake completes encryption\n4. HTTP GET request dispatched over encrypted socket (Application)",
                                        "edge_cases": ["Packet fragmentation when MTU is exceeded", "Head-of-line blocking in TCP vs HTTP/3 over QUIC/UDP"]
                                    },
                                    "intermediate": {
                                        "summary": "Encapsulation, decapsulation, and transport guarantees (TCP vs UDP).",
                                        "explanation": "Data traverses downward through sender layers (encapsulation) adding protocol headers: Application Data -> TCP Segment (Port addresses) -> IP Packet (IP addresses, TTL) -> Ethernet Frame (MAC addresses, CRC check). Receivers decapsulate in reverse order. TCP provides reliable, ordered, byte-stream delivery via 3-way handshakes and sliding window acknowledgments, whereas UDP provides low-latency, connectionless, unacknowledged datagrams.",
                                        "analogy": "TCP is a certified registered courier requiring signatures; UDP is a radio broadcast where missing words are not replayed.",
                                        "example_code_or_text": "# Python socket sending TCP payload:\nimport socket\ns = socket.socket(socket.AF_INET, socket.SOCK_STREAM)\ns.connect(('127.0.0.1', 8080))\ns.sendall(b'GET /health HTTP/1.1\\r\\nHost: localhost\\r\\n\\r\\n')\nresponse = s.recv(4096)",
                                        "edge_cases": ["SYN flood attacks saturating half-open connection queues", "TCP window size exhaustion throttling throughput"]
                                    },
                                    "advanced": {
                                        "summary": "Socket buffer flow control, congestion collapse prevention, and Layer 4 vs Layer 7 load balancing.",
                                        "explanation": "TCP incorporates AIMD (Additive Increase Multiplicative Decrease) algorithms (e.g. Reno, CUBIC, BBR) to dynamically measure RTT (Round Trip Time) and bandwidth-delay product. Layer 4 load balancers (LVS, HAProxy TCP mode) route packets based purely on IP:Port tuples without inspecting payloads, achieving millions of packets per second. Layer 7 balancers (NGINX, Envoy) terminate TLS, inspect HTTP headers/cookies, and route based on URL paths, consuming higher CPU but enabling intelligent routing.",
                                        "analogy": "L4 routing is like an air traffic controller directing planes based on flight numbers; L7 routing is customs opening each package to sort contents.",
                                        "example_code_or_text": "# Linux ss command inspecting TCP socket congestion window (cwnd) and RTT:\n# ss -tin '( dport = :443 )'\n# skmem:(r0,rb131072,t0,tb262144,f0,w0,o0,bl0,d0) cubic cwnd:10 rtt:14.2/2.1",
                                        "edge_cases": ["Silly Window Syndrome", "Path MTU discovery black holes due to ICMP Type 3 Code 4 filtering"]
                                    }
                                },
                                "worked_example": {
                                    "problem": "Trace a client initiating a secure HTTPS request to a web server: identify the exact layer and protocols involved at each step.",
                                    "steps": [
                                        "Step 1 (Application/L7): Application generates `GET /health` request, requests DNS resolution for hostname.",
                                        "Step 2 (Transport/L4): Client assigns ephemeral source port (e.g. 54321) and destination port 443. Prepares SYN packet.",
                                        "Step 3 (Network/L3): Adds Source IP (Client) and Destination IP (Server). Routing table determines default gateway interface.",
                                        "Step 4 (Data Link/L2): Resolves gateway MAC address via ARP cache. Wraps packet in Ethernet frame.",
                                        "Step 5 (Handshake): TCP completes SYN -> SYN/ACK -> ACK. TLS completes ClientHello -> ServerHello -> Key Exchange.",
                                        "Step 6 (Data Transfer): Encrypted HTTP payload transmitted with sliding window ACKs."
                                    ]
                                },
                                "visual_component": {
                                    "title": "Protocol Stack Encapsulation Diagram",
                                    "description": "Visualizing header nesting across Application, Transport, Network, and Link layers.",
                                    "render_type": "network_layers"
                                },
                                "try_it_yourself": {
                                    "prompt": "If a video streaming service prioritizes low latency over zero packet loss, should it choose TCP or UDP as its transport layer?",
                                    "hint": "TCP retransmits lost packets which causes jitter and delay, while UDP drops missing frames without pausing the stream.",
                                    "solution": "UDP! Live media and VoIP protocols (like WebRTC and RTP) leverage UDP to avoid head-of-line blocking and retransmission delays, accepting small packet drops in exchange for real-time delivery."
                                },
                                "key_takeaways": [
                                    "OSI has 7 conceptual layers; production TCP/IP condenses them into 4 functional layers.",
                                    "Encapsulation appends layer-specific headers on transmit; decapsulation strips them on receipt.",
                                    "TCP guarantees reliability, sequencing, and congestion control; UDP guarantees minimal latency and zero connection overhead.",
                                    "Port numbers operate at Layer 4 (Transport); IP addresses operate at Layer 3 (Network); MAC addresses operate at Layer 2 (Data Link)."
                                ]
                            },
                            "knowledge_checks": [
                                {
                                    "id": "kc-net-1",
                                    "question": "At which layer of the OSI model does an IP address operate?",
                                    "options": ["Layer 2 (Data Link)", "Layer 3 (Network)", "Layer 4 (Transport)", "Layer 7 (Application)"],
                                    "correct_index": 1,
                                    "explanation": "IP (Internet Protocol) operates at Layer 3 (Network Layer), responsible for logical host addressing and packet routing across networks.",
                                    "concept_tested": "OSI Layer 3 Network Addressing",
                                    "order_index": 1
                                },
                                {
                                    "id": "kc-net-2",
                                    "question": "What is the primary difference between TCP and UDP transport protocols?",
                                    "options": ["TCP is connectionless and unverified", "TCP guarantees ordered, reliable byte-stream delivery via acknowledgments, while UDP is connectionless and best-effort", "UDP cannot send binary data", "TCP operates at Layer 7 while UDP operates at Layer 3"],
                                    "correct_index": 1,
                                    "explanation": "TCP uses connection handshakes, sequence numbers, and ACKs to guarantee delivery; UDP provides lightweight datagram transport without delivery guarantees.",
                                    "concept_tested": "TCP vs UDP Reliability Tradeoffs",
                                    "order_index": 2
                                },
                                {
                                    "id": "kc-net-3",
                                    "question": "During data encapsulation, what does the transport layer add to the application data payload?",
                                    "options": ["Source and Destination MAC addresses", "Source and Destination Port numbers and sequence data", "Subnet masks and gateway routes", "HTML doctype tags"],
                                    "correct_index": 1,
                                    "explanation": "The Transport Layer (TCP/UDP) adds port numbers to multiplex multiple application connections on the same host, plus sequence numbers in TCP.",
                                    "concept_tested": "Transport Layer Multiplexing and Ports",
                                    "order_index": 3
                                }
                            ]
                        }
                    ]
                }
            ]
        }
    },

    # -------------------------------------------------------------------------
    # 2. Database Transactions & ACID (Added to B.Tech / CS Core)
    # -------------------------------------------------------------------------
    {
        "course_id": "course-btech-cs",
        "subject": {
            "id": "subj-dbms",
            "title": "Database Management Systems & Storage",
            "description": "Relational storage engines, transaction isolation levels, write-ahead logging, and indexing internals.",
            "icon": "fas fa-database",
            "order_index": 5,
            "modules": [
                {
                    "id": "mod-transactions",
                    "title": "Transaction Processing & Concurrency",
                    "description": "ACID guarantees, concurrency anomalies, isolation levels, and two-phase locking.",
                    "order_index": 1,
                    "topics": [
                        {
                            "id": "topic-acid-transactions",
                            "slug": "acid-properties-and-transactions",
                            "title": "ACID Properties & Database Transactions",
                            "summary": "Understand Atomicity, Consistency, Isolation, Durability, transaction isolation levels, and Write-Ahead Logging (WAL).",
                            "est_minutes": 25,
                            "difficulty": "Intermediate",
                            "visual_type": "acid_diagram",
                            "visual_data": """[BEGIN TRANSACTION]
      │
      ├── Deduct $100 from Account A  ──> In-memory buffer
      ├── Add $100 to Account B       ──> In-memory buffer
      │
[COMMIT]
      │
      ├── 1. Write-Ahead Log (WAL) appended to persistent disk (Durability)
      ├── 2. Isolation barriers release row locks (Isolation)
      ├── 3. System invariants verified (Consistency)
      └── 4. All changes succeed together or none do (Atomicity)""",
                            "content": {
                                "what_is_it": "A database transaction is a logical unit of work consisting of one or more SQL operations. ACID is the set of four foundational guarantees (Atomicity, Consistency, Isolation, Durability) that ensure reliable processing even during server crashes, network partitions, or concurrent modifications.",
                                "why_it_matters": "Financial systems, inventory counters, payment gateways, and user accounts require transactional guarantees. Without ACID, concurrent requests cause dirty reads, lost updates, negative account balances, and unrecoverable data corruption.",
                                "explanations": {
                                    "beginner": {
                                        "summary": "All-or-nothing execution that prevents half-finished actions.",
                                        "explanation": "Imagine sending money from Alice to Bob. Step 1 subtracts $50 from Alice; Step 2 adds $50 to Bob. If the server loses power between Step 1 and Step 2 without a transaction, Alice's $50 disappears forever. An ACID transaction rolls back Step 1 if Step 2 cannot complete.",
                                        "analogy": "A physical cash transfer: both hands must complete the handover simultaneously; if one drops the cash, the deal is cancelled.",
                                        "example_code_or_text": "BEGIN TRANSACTION;\nUPDATE accounts SET balance = balance - 100 WHERE id = 1;\nUPDATE accounts SET balance = balance + 100 WHERE id = 2;\nCOMMIT;",
                                        "edge_cases": ["Power failure mid-transaction (aborts and rolls back on restart)", "Uncommitted changes visible to another connection"]
                                    },
                                    "intermediate": {
                                        "summary": "The four pillars: Atomicity, Consistency, Isolation, and Durability.",
                                        "explanation": "1. Atomicity: The transaction is indivisible ('all or nothing').\n2. Consistency: Transitions the DB from one valid state to another, enforcing constraints (foreign keys, CHECK constraints).\n3. Isolation: Concurrent transactions execute without mutual interference. The standard ANSI SQL isolation levels are Read Uncommitted, Read Committed, Repeatable Read, and Serializable.\n4. Durability: Once a transaction commits, its effects persist permanently even across power failures via Write-Ahead Logging (WAL).",
                                        "analogy": "A bank vault with individual safe deposit rooms (Isolation) and an immutable paper ledger (Durability).",
                                        "example_code_or_text": "-- Setting transaction isolation in PostgreSQL / MySQL:\nSET TRANSACTION ISOLATION LEVEL REPEATABLE READ;\nBEGIN;\nSELECT balance FROM accounts WHERE id = 1;\n-- Even if another transaction updates account 1 and commits,\n-- this transaction sees the snapshot from its start.\nCOMMIT;",
                                        "edge_cases": ["Dirty Read (reading uncommitted data)", "Non-repeatable Read (re-reading row returns modified values)", "Phantom Read (re-running range query finds new rows)"]
                                    },
                                    "advanced": {
                                        "summary": "Multi-Version Concurrency Control (MVCC), Write-Ahead Logging (WAL), and distributed 2PC.",
                                        "explanation": "Modern RDBMS (PostgreSQL, InnoDB) avoid read-locks using MVCC: readers do not block writers, and writers do not block readers. Each row carries transaction visibility timestamps (xmin, xmax). Write-Ahead Logging enforces the WAL protocol: log records must reach non-volatile disk before dirty data pages are flushed. Distributed databases employ Two-Phase Commit (Prepare -> Commit) or consensus algorithms (Raft, Paxos) to achieve distributed ACID across partitions.",
                                        "analogy": "Photocopying a document to edit your own draft without locking the original binder from other readers.",
                                        "example_code_or_text": "-- Inspecting WAL status in SQLite / Postgres\nPRAGMA journal_mode = WAL;\nPRAGMA synchronous = NORMAL;",
                                        "edge_cases": ["Write skew anomalies in Snapshot Isolation", "Two-Phase Commit blocking coordinator failure"]
                                    }
                                },
                                "worked_example": {
                                    "problem": "Given two concurrent transactions T1 and T2 modifying an account balance with initial balance $1000:\nT1 reads $1000, subtracts $200.\nT2 reads $1000, subtracts $300.\nT1 commits $800. T2 commits $700.\nIdentify the concurrency anomaly and how to prevent it.",
                                    "steps": [
                                        "Step 1: Notice that T2 overwrites T1's deduction because T2 read an outdated balance ($1000) before T1 committed.",
                                        "Step 2: The final stored balance is $700 instead of the correct $500 ($1000 - $200 - $300).",
                                        "Step 3: This anomaly is the classic 'Lost Update' problem.",
                                        "Step 4: Prevention: Use atomic update syntax (`UPDATE accounts SET balance = balance - 200 WHERE id = 1`) or row-level pessimistic locking (`SELECT ... FOR UPDATE`), or Repeatable Read / Serializable isolation."
                                    ]
                                },
                                "visual_component": {
                                    "title": "Transaction Isolation Anomalies Matrix",
                                    "description": "Chart mapping Read Uncommitted, Read Committed, Repeatable Read, and Serializable against Dirty Read, Non-repeatable Read, and Phantom Read.",
                                    "render_type": "acid_diagram"
                                },
                                "try_it_yourself": {
                                    "prompt": "If a transaction commits, and 1 millisecond later the database server loses power, why is the committed data still intact upon restart?",
                                    "hint": "Consider the 'D' in ACID and what component writes to disk before confirmation.",
                                    "solution": "Durability guarantees this through Write-Ahead Logging (WAL)! Before confirming COMMIT to the client, the transaction engine fsyncs log records to non-volatile storage. Upon reboot, crash recovery replays the WAL to reconstruct committed state."
                                },
                                "key_takeaways": [
                                    "Atomicity ensures all-or-nothing completion via rollback segments / undo logs.",
                                    "Consistency preserves database schema constraints and domain invariants.",
                                    "Isolation levels prevent concurrency anomalies: Read Committed prevents dirty reads; Repeatable Read prevents non-repeatable reads; Serializable prevents phantoms.",
                                    "Durability guarantees committed transactions survive power failures via Write-Ahead Logs."
                                ]
                            },
                            "knowledge_checks": [
                                {
                                    "id": "kc-acid-1",
                                    "question": "What concurrency anomaly occurs when a transaction reads data that has been modified by another concurrent transaction that has NOT yet committed?",
                                    "options": ["Dirty Read", "Phantom Read", "Non-repeatable Read", "Deadlock"],
                                    "correct_index": 0,
                                    "explanation": "A Dirty Read happens when Transaction A reads uncommitted writes from Transaction B. If B then rolls back, A acted on invalid, non-existent state.",
                                    "concept_tested": "Dirty Read Anomaly",
                                    "order_index": 1
                                },
                                {
                                    "id": "kc-acid-2",
                                    "question": "How does Write-Ahead Logging (WAL) ensure the Durability property of ACID?",
                                    "options": ["By encrypting all database tables", "By writing change records to persistent disk storage before acknowledging COMMIT", "By preventing two users from accessing the database at the same time", "By deleting old tables periodically"],
                                    "correct_index": 1,
                                    "explanation": "The WAL protocol mandates that log records describing data mutations must be flushed to non-volatile disk before the transaction commits or dirty data pages are written.",
                                    "concept_tested": "Write-Ahead Logging and Durability",
                                    "order_index": 2
                                },
                                {
                                    "id": "kc-acid-3",
                                    "question": "Which ANSI SQL isolation level completely eliminates Dirty Reads, Non-repeatable Reads, and Phantom Reads?",
                                    "options": ["Read Uncommitted", "Read Committed", "Repeatable Read", "Serializable"],
                                    "correct_index": 3,
                                    "explanation": "Serializable is the highest isolation level. It guarantees execution is equivalent to some serial (sequential) ordering of transactions, eliminating all concurrency anomalies.",
                                    "concept_tested": "Serializable Isolation Level",
                                    "order_index": 3
                                }
                            ]
                        }
                    ]
                }
            ]
        }
    },

    # -------------------------------------------------------------------------
    # 3. Git Branching & Merges (Added to Programming Course)
    # -------------------------------------------------------------------------
    {
        "course_id": "course-programming",
        "subject": {
            "id": "subj-git",
            "title": "Version Control & Collaboration with Git",
            "description": "Distributed version control mechanics, commit DAGs, branching models, merge strategies, and conflict resolution.",
            "icon": "fas fa-code-branch",
            "order_index": 4,
            "modules": [
                {
                    "id": "mod-git-branching",
                    "title": "Branching Workflows & Tree Manipulation",
                    "description": "Git commit DAG, branch pointers, fast-forward vs 3-way merges, and conflict resolution.",
                    "order_index": 1,
                    "topics": [
                        {
                            "id": "topic-git-branching",
                            "slug": "git-branching-and-merge-conflicts",
                            "title": "Git Branching, Merges & Conflict Resolution",
                            "summary": "Master the Git DAG, branch references, fast-forward merges, three-way merge commits, and step-by-step conflict resolution.",
                            "est_minutes": 20,
                            "difficulty": "Beginner",
                            "visual_type": "git_dag",
                            "visual_data": """[C1] ─── [C2] ─── [C3] (main)
           \\
            [C4] ─── [C5] (feature-auth)
                      ↑
               Three-Way Merge
                      ↓
[C1] ─── [C2] ─── [C3] ─────── [C6: Merge Commit] (HEAD -> main)
           \\                  /
            [C4] ─────── [C5] /""",
                            "content": {
                                "what_is_it": "In Git, a branch is not a copy of code; it is a lightweight 41-byte pointer referencing a specific commit in a Directed Acyclic Graph (DAG). Merging integrates changes from one branch into another using either a Fast-Forward or a Three-Way Merge algorithm.",
                                "why_it_matters": "Every modern software engineering team works in parallel branches. Mastering branch management, PR lifecycles, and merge conflict resolution prevents accidental overwrites and ensures clean, bisectable commit histories.",
                                "explanations": {
                                    "beginner": {
                                        "summary": "Bookmarks in an interactive story.",
                                        "explanation": "Imagine writing a novel. Main is the published book. To test an alternate ending, you insert a sticky note bookmark called 'new-ending' and write two new chapters. If you like the ending, you bring those pages into the main manuscript. A merge conflict only happens if you edited the exact same line on both branches.",
                                        "analogy": "Railway tracks branching off a main line for construction, then switching back onto the main track.",
                                        "example_code_or_text": "# Creating and merging a branch:\ngit checkout -b feature/auth\n# make changes...\ngit commit -m 'Implement JWT auth'\ngit checkout main\ngit merge feature/auth",
                                        "edge_cases": ["Detached HEAD state (checking out a commit directly instead of a branch)", "Untracked files overwritten by checkout"]
                                    },
                                    "intermediate": {
                                        "summary": "Fast-forward vs 3-way merges and resolving conflict markers.",
                                        "explanation": "If no new commits were added to `main` since branching, Git performs a Fast-Forward: it simply advances the branch pointer forward without creating a merge commit. If both branches diverged, Git finds the Common Ancestor (Base), and compares the tips of both branches to create a 3-way merge commit with two parents.\n\nWhen both branches modify the same line differently, Git halts and inserts conflict markers:\n`<<<<<<< HEAD` (current branch)\n`=======` (separator)\n`>>>>>>> feature` (incoming branch)",
                                        "analogy": "Two editors revising the same paragraph simultaneously; human review is required to choose the final wording.",
                                        "example_code_or_text": "# Conflict markers in code:\n<<<<<<< HEAD\nconst API_URL = 'https://api.v1.prod.com';\n=======\nconst API_URL = 'https://api.v2.prod.com';\n>>>>>>> feature/v2-upgrade\n\n# Resolution: edit file to desired line, remove markers, then:\ngit add file.js\ngit commit -m 'Merge feature/v2-upgrade resolving API_URL'",
                                        "edge_cases": ["Binary file merge conflicts (images, PDFs)", "Merge conflict inside git submodules"]
                                    },
                                    "advanced": {
                                        "summary": "Merge vs Rebase tradeoffs, git rerere, and reflog recovery.",
                                        "explanation": "`git rebase` replays commits onto a new base commit, creating a linear history without merge bubbles. However, rebasing shared public branches rewrites SHA-1 hashes and violates collaborative safety. `git rerere` (Reuse Recorded Resolution) remembers how you resolved conflict chunks and reapplies them automatically. If a bad merge or rebase loses commits, `git reflog` tracks every movement of HEAD, enabling 100% recovery of unreachable commits.",
                                        "analogy": "Rebasing is lifting your building and placing it on a newly built foundation, rather than building a bridge between two towers.",
                                        "example_code_or_text": "# Recovering an accidental lost commit via reflog:\ngit reflog\n# 3a1f9e2 HEAD@{1}: commit: critical lost code\ngit reset --hard HEAD@{1}",
                                        "edge_cases": ["Rebasing pushed public branches breaking teammates' histories", "Squash-merging losing individual author attributions"]
                                    }
                                },
                                "worked_example": {
                                    "problem": "You run `git merge feature-payments` into `main`, and Git flags a conflict in `config.py`. Walk through the exact command-line steps to resolve it cleanly.",
                                    "steps": [
                                        "Step 1: Check status: `git status` reveals `both modified: config.py`.",
                                        "Step 2: Open `config.py` in editor. Locate `<<<<<<< HEAD` and `>>>>>>> feature-payments` markers.",
                                        "Step 3: Decide on the combined configuration, delete markers and unwanted lines.",
                                        "Step 4: Stage the resolved file: `git add config.py`.",
                                        "Step 5: Verify status: `git status` shows `All conflicts fixed but you are still merging`.",
                                        "Step 6: Finalize merge commit: `git commit -m 'Merge branch feature-payments resolving config conflicts'`."
                                    ]
                                },
                                "visual_component": {
                                    "title": "Git DAG Branching & Merge Commit Flow",
                                    "description": "Visualizing commit parents and three-way merge resolution.",
                                    "render_type": "git_dag"
                                },
                                "try_it_yourself": {
                                    "prompt": "If branch `feature` was branched off `main`, and no one added any new commits to `main` while you worked, will `git merge feature` create a merge commit by default?",
                                    "hint": "Think about the fast-forward condition.",
                                    "solution": "No! Git performs a Fast-Forward merge by default, simply moving the `main` pointer forward to point to `feature`'s latest commit. A merge commit is only generated if `--no-ff` is explicitly requested or if the branches diverged."
                                },
                                "key_takeaways": [
                                    "A Git branch is a movable pointer to a commit hash in the commit DAG.",
                                    "Fast-forward moves pointer forward; 3-way merge creates a merge commit with two parents.",
                                    "Conflict markers (`<<<<<<<`, `=======`, `>>>>>>>`) isolate diverging modifications for manual resolution.",
                                    "`git reflog` is your safety net to recover lost commits even after destructive resets."
                                ]
                            },
                            "knowledge_checks": [
                                {
                                    "id": "kc-git-1",
                                    "question": "What is a Git branch under the hood?",
                                    "options": ["A full duplicated directory of all files in the project", "A lightweight, movable 41-byte pointer referencing a commit SHA-1/SHA-256", "A remote zip archive stored on GitHub", "A database table locking files from concurrent edits"],
                                    "correct_index": 1,
                                    "explanation": "In Git, branches are simply references (files inside `.git/refs/heads/`) containing the 40-character commit hash they currently point to.",
                                    "concept_tested": "Git Branch Pointer Mechanics",
                                    "order_index": 1
                                },
                                {
                                    "id": "kc-git-2",
                                    "question": "When does Git trigger a merge conflict?",
                                    "options": ["Whenever any two branches are merged", "When the same lines in the same file are modified differently in both branches since their common ancestor", "When you have more than 5 commits on a branch", "When merging a Python file into an HTML file"],
                                    "correct_index": 1,
                                    "explanation": "A merge conflict occurs only when Git cannot automatically reconcile differing edits made to the exact same line range in both branches.",
                                    "concept_tested": "Merge Conflict Triggers",
                                    "order_index": 2
                                },
                                {
                                    "id": "kc-git-3",
                                    "question": "If you accidentally run `git reset --hard` and lose recent commits, which Git command allows you to find and restore them?",
                                    "options": ["git status", "git log -p", "git reflog", "git prune"],
                                    "correct_index": 2,
                                    "explanation": "`git reflog` records every update to the HEAD reference, allowing you to locate and check out commits even if they are no longer reachable by any branch.",
                                    "concept_tested": "Commit Recovery with Git Reflog",
                                    "order_index": 3
                                }
                            ]
                        }
                    ]
                }
            ]
        }
    },

    # -------------------------------------------------------------------------
    # 4. Node.js Event Loop (Added to Programming Course)
    # -------------------------------------------------------------------------
    {
        "course_id": "course-programming",
        "subject": {
            "id": "subj-nodejs",
            "title": "Backend JavaScript & Node.js Architecture",
            "description": "Server-side JavaScript runtimes, event-driven architecture, non-blocking I/O, and microtask queues.",
            "icon": "fab fa-node-js",
            "order_index": 5,
            "modules": [
                {
                    "id": "mod-event-loop",
                    "title": "Runtime Architecture & Libuv",
                    "description": "Single thread model, libuv worker pool, event loop phases, and task queues.",
                    "order_index": 1,
                    "topics": [
                        {
                            "id": "topic-nodejs-event-loop",
                            "slug": "nodejs-event-loop-and-architecture",
                            "title": "Node.js Event Loop & Libuv Architecture",
                            "summary": "Explore single-threaded non-blocking I/O, the 6 event loop phases, microtask queue priorities, and the libuv worker pool.",
                            "est_minutes": 30,
                            "difficulty": "Advanced",
                            "visual_type": "event_loop_phases",
                            "visual_data": """   ┌──────────────────────────────────────────┐
┌─>│                timers                    │ (setTimeout, setInterval)
│  └────────────────────┬─────────────────────┘
│  ┌────────────────────┴─────────────────────┐
│  │            pending callbacks             │ (I/O errors, OS callbacks)
│  └────────────────────┬─────────────────────┘
│  ┌────────────────────┴─────────────────────┐
│  │               idle, prepare              │ (internal libuv operations)
│  └────────────────────┬─────────────────────┘
│  ┌────────────────────┴─────────────────────┐
│  │                   poll                   │ (retrieve new I/O events, block)
│  └────────────────────┬─────────────────────┘
│  ┌────────────────────┴─────────────────────┐
│  │                  check                   │ (setImmediate callbacks)
│  └────────────────────┬─────────────────────┘
│  ┌────────────────────┴─────────────────────┐
│  │              close callbacks             │ (socket.on('close'))
└──┴──────────────────────────────────────────┘
      [Microtasks run between every phase: process.nextTick -> Promises]""",
                            "content": {
                                "what_is_it": "Node.js runs JavaScript on a single execution thread powered by Google V8, but offloads asynchronous I/O (filesystem, sockets, encryption, compression) to C++ and the underlying OS via the libuv abstraction library and its thread pool.",
                                "why_it_matters": "High-concurrency servers handle tens of thousands of simultaneous socket connections with a single thread. Understanding the event loop phases prevents blocking the main thread, CPU starvation, and unpredictable asynchronous execution order.",
                                "explanations": {
                                    "beginner": {
                                        "summary": "A single waiter taking orders in a busy restaurant.",
                                        "explanation": "Instead of assigning one waiter per table (multi-threaded model where threads block), one fast waiter takes orders, hands tickets to kitchen cooks (libuv thread pool / OS kernels), and delivers dishes as soon as the kitchen dings the bell.",
                                        "analogy": "A fast checkout clerk taking barcodes while bags are packed in the background by separate automated belts.",
                                        "example_code_or_text": "console.log('1: Start');\nsetTimeout(() => console.log('2: Timeout'), 0);\nPromise.resolve().then(() => console.log('3: Promise'));\nconsole.log('4: End');\n// Output: 1, 4, 3, 2",
                                        "edge_cases": ["Running heavy CPU calculations (JSON parsing 500MB payload) freezes all other incoming requests"]
                                    },
                                    "intermediate": {
                                        "summary": "Event loop phases, task queues, and microtask priority.",
                                        "explanation": "The event loop executes in 6 distinct phases:\n1. Timers: executes `setTimeout` and `setInterval`.\n2. Pending callbacks: executes system I/O errors.\n3. Idle, prepare: internal usage.\n4. Poll: retrieves new I/O events and executes their callbacks.\n5. Check: executes `setImmediate` callbacks.\n6. Close: executes cleanup (`socket.on('close')`).\nCrucially, Microtasks (`process.nextTick` followed by Promise rejections/resolutions) execute IMMEDIATELY after the current operation finishes, before moving to the next event loop phase.",
                                        "analogy": "VIP queue jumpers: microtasks jump ahead of regular phase queues every time an individual callback completes.",
                                        "example_code_or_text": "process.nextTick(() => console.log('nextTick (highest microtask priority)'));\nPromise.resolve().then(() => console.log('Promise (microtask)'));\nsetImmediate(() => console.log('setImmediate (check phase)'));\nsetTimeout(() => console.log('setTimeout (timers phase)'), 0);",
                                        "edge_cases": ["Recursive process.nextTick calls causing event loop starvation (freezing I/O)"]
                                    },
                                    "advanced": {
                                        "summary": "Libuv thread pool sizing, crypto/fs bottlenecks, and worker threads.",
                                        "explanation": "Network sockets in Node use OS-level asynchronous notification mechanisms (`epoll` on Linux, `kqueue` on macOS, `IOCP` on Windows) which require ZERO thread pool threads. However, filesystem operations (`fs.readFile`), DNS lookups (`dns.lookup`), and crypto routines (`crypto.pbkdf2`) use libuv's default 4-thread pool (`UV_THREADPOOL_SIZE`). For CPU-bound parallel processing, modern Node utilizes `worker_threads` to spawn true parallel V8 isolates with SharedArrayBuffer access.",
                                        "analogy": "A central coordinator delegating heavy background tasks to a fixed 4-person crew; if all 4 are grinding grain, no one can chop wood.",
                                        "example_code_or_text": "# Increasing libuv thread pool size for crypto-heavy APIs:\nUV_THREADPOOL_SIZE=16 node server.js",
                                        "edge_cases": ["UV_THREADPOOL_SIZE saturation delaying filesystem reads behind slow crypto hashes"]
                                    }
                                },
                                "worked_example": {
                                    "problem": "Predict the exact console log output order for this Node.js script:\n```javascript\nconsole.log('A');\nsetTimeout(() => console.log('B'), 0);\nsetImmediate(() => console.log('C'));\nPromise.resolve().then(() => console.log('D'));\nprocess.nextTick(() => console.log('E'));\nconsole.log('F');\n```",
                                    "steps": [
                                        "Step 1: Synchronous code executes first: logs 'A', registers callbacks, then logs 'F'.",
                                        "Step 2: Microtasks drain before event loop phases. `process.nextTick` has precedence over Promises -> logs 'E'.",
                                        "Step 3: Remaining microtask queue drains: Promise callback logs 'D'.",
                                        "Step 4: Event loop enters Timers phase -> executes expired timeout callback, logs 'B'.",
                                        "Step 5: Event loop proceeds through Poll to Check phase -> executes setImmediate, logs 'C'.",
                                        "Step 6: Final Sequence: A, F, E, D, B, C."
                                    ]
                                },
                                "visual_component": {
                                    "title": "Node.js Event Loop & Microtask Execution Cycle",
                                    "description": "Visual diagram showing Timers, Poll, Check phases and Microtask interception.",
                                    "render_type": "event_loop_phases"
                                },
                                "try_it_yourself": {
                                    "prompt": "Why does `dns.lookup('google.com')` block a libuv thread while an HTTP incoming request socket does not?",
                                    "hint": "Think about synchronous C library calls (getaddrinfo) versus non-blocking OS socket handles.",
                                    "solution": "`dns.lookup` wraps the synchronous POSIX `getaddrinfo(3)` system call which has no async OS socket interface, forcing libuv to execute it in its thread pool. Socket connections, by contrast, use native kernel async primitives (epoll/kqueue/IOCP) on the event loop."
                                },
                                "key_takeaways": [
                                    "Node.js runs JavaScript on a single thread; async I/O is managed by libuv.",
                                    "Microtask queues (`process.nextTick`, Promises) execute between each callback and phase transition.",
                                    "`setTimeout(..., 0)` runs in the Timers phase; `setImmediate(...)` runs in the Check phase.",
                                    "Never execute heavy CPU computation on the main thread; use `worker_threads` or microservices."
                                ]
                            },
                            "knowledge_checks": [
                                {
                                    "id": "kc-node-1",
                                    "question": "Which task queue executes with the highest priority immediately after the currently running operation finishes in Node.js?",
                                    "options": ["Timers phase (setTimeout)", "Check phase (setImmediate)", "process.nextTick queue", "Poll phase (I/O callbacks)"],
                                    "correct_index": 2,
                                    "explanation": "The `process.nextTick` queue is drained immediately after the current operation finishes, before any other microtasks or event loop phases.",
                                    "concept_tested": "Microtask Queue Priority in Node.js",
                                    "order_index": 1
                                },
                                {
                                    "id": "kc-node-2",
                                    "question": "What is the default size of the libuv thread pool used for filesystem and crypto tasks in Node.js?",
                                    "options": ["1", "4", "16", "Unlimited"],
                                    "correct_index": 1,
                                    "explanation": "By default, libuv allocates 4 worker threads for synchronous system calls like filesystem operations and PBKDF2 hashing (adjustable via UV_THREADPOOL_SIZE).",
                                    "concept_tested": "Libuv Thread Pool Sizing",
                                    "order_index": 2
                                },
                                {
                                    "id": "kc-node-3",
                                    "question": "In which event loop phase are `setImmediate()` callbacks executed?",
                                    "options": ["Timers phase", "Poll phase", "Check phase", "Close callbacks phase"],
                                    "correct_index": 2,
                                    "explanation": "`setImmediate()` callbacks are explicitly scheduled to execute during the Check phase, which runs immediately after the Poll phase.",
                                    "concept_tested": "Event Loop Check Phase and setImmediate",
                                    "order_index": 3
                                }
                            ]
                        }
                    ]
                }
            ]
        }
    },

    # -------------------------------------------------------------------------
    # 5. Logistic Regression & Classification Metrics (Added to B.Tech / ML)
    # -------------------------------------------------------------------------
    {
        "course_id": "course-btech-cs",
        "subject": {
            "id": "subj-ml-applied",
            "title": "Supervised Learning & Model Evaluation",
            "description": "Classification algorithms, loss optimization, decision boundaries, and model diagnostic metrics.",
            "icon": "fas fa-brain",
            "order_index": 6,
            "modules": [
                {
                    "id": "mod-classification",
                    "title": "Supervised Classification Models",
                    "description": "Logistic regression, odds ratios, decision boundaries, and evaluation metrics.",
                    "order_index": 1,
                    "topics": [
                        {
                            "id": "topic-logistic-regression",
                            "slug": "logistic-regression-and-classification",
                            "title": "Logistic Regression & Classification Metrics",
                            "summary": "Master binary classification with logistic regression, sigmoid activation, log-odds, cross-entropy loss, and confusion matrix metrics.",
                            "est_minutes": 25,
                            "difficulty": "Intermediate",
                            "visual_type": "sigmoid_curve",
                            "visual_data": """P(Y=1)
  1.0 ┤                 ╭───────────────
      │                ╭╯
  0.5 ┼───────────────●────────────────  Decision Threshold (0.5)
      │             ╭╯
  0.0 ┴────────────╯────────────────────
                 z = w·x + b""",
                            "content": {
                                "what_is_it": "Logistic Regression is a foundational supervised learning algorithm for binary classification. It models the probability of a binary outcome by passing a linear combination of features through the non-linear Sigmoid (logistic) function: σ(z) = 1 / (1 + e^(-z)).",
                                "why_it_matters": "Logistic regression powers spam filters, medical diagnostics (disease vs healthy), click-through rate prediction, and credit risk scoring. Its coefficients provide direct interpretability as odds ratios.",
                                "explanations": {
                                    "beginner": {
                                        "summary": "A probability dial between 0% and 100%.",
                                        "explanation": "Linear regression outputs any number (from negative infinity to positive infinity), which doesn't work for yes/no questions. Logistic regression bends that straight line into an S-curve (sigmoid) so the output is strictly between 0.0 and 1.0 (a probability). If output >= 0.5, we predict YES; otherwise NO.",
                                        "analogy": "A dimmer switch constrained strictly between completely off (0) and full brightness (1).",
                                        "example_code_or_text": "import numpy as np\ndef sigmoid(z):\n    return 1 / (1 + np.exp(-z))\n\n# z = 0 -> probability = 0.5\nprint(sigmoid(0)) # 0.5",
                                        "edge_cases": ["Classes completely linearly separable causing weights to diverge to infinity"]
                                    },
                                    "intermediate": {
                                        "summary": "Log-odds, binary cross-entropy loss, and decision boundaries.",
                                        "explanation": "Logistic regression models the log-odds (logit): ln(p / (1 - p)) = w·x + b. Instead of Mean Squared Error (which produces non-convex local minima for sigmoid outputs), it optimizes the convex Binary Cross-Entropy (Log Loss) function: L = -[y·log(p) + (1 - y)·log(1 - p)].\n\nEvaluation relies on the Confusion Matrix:\n- Precision = TP / (TP + FP) (Quality of positive claims)\n- Recall = TP / (TP + FN) (Completeness of positive capture)\n- F1-Score = 2 * (Precision * Recall) / (Precision + Recall) (Harmonic mean)",
                                        "analogy": "Airport security: High Recall catches all threats even with false alarms; High Precision avoids bothering innocent passengers.",
                                        "example_code_or_text": "from sklearn.linear_model import LogisticRegression\nfrom sklearn.metrics import classification_report\n\nclf = LogisticRegression()\nclf.fit(X_train, y_train)\ny_pred = clf.predict(X_test)\nprint(classification_report(y_test, y_pred))",
                                        "edge_cases": ["Class imbalance (e.g. 99% negative cases) rendering accuracy useless"]
                                    },
                                    "advanced": {
                                        "summary": "ROC-AUC curves, L1/L2 regularization, and threshold calibration.",
                                        "explanation": "Classification accuracy fails on imbalanced data. The ROC (Receiver Operating Characteristic) curve plots True Positive Rate (Recall) vs False Positive Rate (1 - Specificity) across all decision thresholds. AUC (Area Under Curve) measures threshold-invariant discrimination ability: 0.5 is random guessing; 1.0 is perfect discrimination. Regularization penalizes extreme weights: L2 (Ridge) shrinks weights toward zero; L1 (Lasso) drives non-informative feature weights to exactly zero, performing automated feature selection.",
                                        "analogy": "Grading a student not on one pass/fail cutoff, but measuring their ranking across every possible exam grade threshold.",
                                        "example_code_or_text": "# Threshold tuning for cancer detection (favoring recall):\nprobabilities = clf.predict_proba(X_test)[:, 1]\ny_custom_pred = (probabilities >= 0.2).astype(int)",
                                        "edge_cases": ["Multicollinearity inflating coefficient variance", "Severe class imbalance requiring focal loss or SMOTE"]
                                    }
                                },
                                "worked_example": {
                                    "problem": "A spam filter evaluated on 100 emails yields: 40 True Positives (actual spam flagged), 10 False Positives (inbox email flagged as spam), 5 False Negatives (spam missed), and 45 True Negatives. Calculate Precision, Recall, and Accuracy.",
                                    "steps": [
                                        "Step 1: Total emails = 40 + 10 + 5 + 45 = 100.",
                                        "Step 2: Accuracy = (TP + TN) / Total = (40 + 45) / 100 = 85.0%.",
                                        "Step 3: Precision = TP / (TP + FP) = 40 / (40 + 10) = 40 / 50 = 80.0%.",
                                        "Step 4: Recall (Sensitivity) = TP / (TP + FN) = 40 / (40 + 5) = 40 / 45 = 88.9%.",
                                        "Step 5: Interpretation: When the system predicts spam, it is right 80% of the time; it successfully catches 88.9% of all spam."
                                    ]
                                },
                                "visual_component": {
                                    "title": "Confusion Matrix & Metric Formulas",
                                    "description": "Grid diagram defining True Positive, False Positive, True Negative, False Negative with Precision and Recall equations.",
                                    "render_type": "confusion_matrix"
                                },
                                "try_it_yourself": {
                                    "prompt": "In a medical screening test for a rare, deadly virus, which metric is more critical to maximize: Precision or Recall?",
                                    "hint": "Consider the real-world consequence of a False Negative (missing an infected patient) vs a False Positive (administering a secondary confirmatory test).",
                                    "solution": "Recall! Missing an infected patient (False Negative) could be fatal. Maximizing Recall ensures nearly all sick patients are caught, even if some healthy patients receive False Positives that are later ruled out by secondary testing."
                                },
                                "key_takeaways": [
                                    "Logistic regression applies the Sigmoid activation function to map linear outputs into probabilities [0, 1].",
                                    "Binary Cross-Entropy Loss (Log Loss) provides a convex optimization landscape for gradient descent.",
                                    "Accuracy is misleading for imbalanced datasets; always inspect Precision, Recall, and F1-score.",
                                    "ROC-AUC evaluates classification performance independently of any single arbitrary decision threshold."
                                ]
                            },
                            "knowledge_checks": [
                                {
                                    "id": "kc-logreg-1",
                                    "question": "What is the mathematical output range of the Sigmoid function used in logistic regression?",
                                    "options": ["[-1.0, 1.0]", "[0.0, 1.0]", "[-∞, +∞]", "[0.0, +∞]"],
                                    "correct_index": 1,
                                    "explanation": "The Sigmoid function σ(z) = 1 / (1 + e^-z) asymptotes at 0 as z -> -∞ and 1 as z -> +∞, producing outputs strictly bounded in (0, 1).",
                                    "concept_tested": "Sigmoid Function Mathematical Range",
                                    "order_index": 1
                                },
                                {
                                    "id": "kc-logreg-2",
                                    "question": "Which metric measures the percentage of actual positive cases that were correctly identified by the model?",
                                    "options": ["Precision", "Recall (Sensitivity)", "Specificity", "False Positive Rate"],
                                    "correct_index": 1,
                                    "explanation": "Recall = TP / (TP + FN). It measures the proportion of actual positives that the model successfully captured.",
                                    "concept_tested": "Recall Metric Definition",
                                    "order_index": 2
                                },
                                {
                                    "id": "kc-logreg-3",
                                    "question": "Why is Mean Squared Error (MSE) generally avoided when training logistic regression with gradient descent?",
                                    "options": ["MSE cannot handle floating point numbers", "Passing sigmoid outputs through MSE yields a non-convex loss surface with many local minima", "MSE only works for computer vision", "MSE always equals zero for binary data"],
                                    "correct_index": 1,
                                    "explanation": "Using MSE with the non-linear sigmoid activation creates a non-convex loss function with local minima and flat regions; Binary Cross-Entropy guarantees a convex surface.",
                                    "concept_tested": "Binary Cross-Entropy Convexity",
                                    "order_index": 3
                                }
                            ]
                        }
                    ]
                }
            ]
        }
    },

    # -------------------------------------------------------------------------
    # 6. Pandas DataFrames (Added to Programming Course)
    # -------------------------------------------------------------------------
    {
        "course_id": "course-programming",
        "subject": {
            "id": "subj-pandas",
            "title": "Data Analysis & Manipulation with Pandas",
            "description": "Two-dimensional tabular data structures, boolean filtering, group-by aggregations, joins, and missing value imputation.",
            "icon": "fas fa-table",
            "order_index": 6,
            "modules": [
                {
                    "id": "mod-dataframes",
                    "title": "Core Structures & Data Wrangling",
                    "description": "Series vs DataFrames, loc vs iloc, filtering, and group-by transformations.",
                    "order_index": 1,
                    "topics": [
                        {
                            "id": "topic-pandas-dataframes",
                            "slug": "pandas-dataframes-and-data-wrangling",
                            "title": "Pandas DataFrames: Filtering, Indexing & Aggregations",
                            "summary": "Master tabular data structures in Python: Series vs DataFrame, label-based (loc) vs integer-based (iloc) indexing, boolean masks, and GroupBy aggregations.",
                            "est_minutes": 25,
                            "difficulty": "Intermediate",
                            "visual_type": "dataframe_table",
                            "visual_data": """Index │ 'name'  │ 'department' │ 'salary'
──────┼─────────┼──────────────┼──────────
  0   │ Alice   │ Engineering  │ 120000
  1   │ Bob     │ Marketing    │  95000
  2   │ Charlie │ Engineering  │ 135000
  
# df.loc[df['department'] == 'Engineering', 'salary'].mean() -> $127,500""",
                            "content": {
                                "what_is_it": "Pandas is the premier data manipulation library for Python. A DataFrame is a 2-dimensional, size-mutable, tabular data structure with labeled axes (rows and columns), built on top of high-performance contiguous NumPy arrays.",
                                "why_it_matters": "Before any data can train an ML model, generate executive business intelligence, or clean resume text, it must be wrangled. Pandas is the industry standard for exploratory data analysis (EDA), data cleaning, and feature engineering.",
                                "explanations": {
                                    "beginner": {
                                        "summary": "A superpowered Excel spreadsheet inside Python.",
                                        "explanation": "A Series is a single column of data with row labels (index). A DataFrame is a collection of Series sharing the same index—exactly like a database table or spreadsheet. You can filter rows, calculate averages, and combine columns in a single line of code.",
                                        "analogy": "An interactive digital ledger where every row has an ID and every column has a name tag.",
                                        "example_code_or_text": "import pandas as pd\ndata = {'name': ['Alice', 'Bob'], 'score': [92, 85]}\ndf = pd.DataFrame(data)\nprint(df[df['score'] > 90])",
                                        "edge_cases": ["Mixing data types in a single column casting entire Series to object dtype"]
                                    },
                                    "intermediate": {
                                        "summary": "loc vs iloc indexing, boolean masking, and GroupBy operations.",
                                        "explanation": "1. `df.loc[row_label, col_label]`: Label-based indexing (inclusive of end bounds).\n2. `df.iloc[row_idx, col_idx]`: Integer position-based indexing (0-indexed, exclusive of end bounds).\n3. Boolean masking evaluates conditions element-wise: `df[df['age'] >= 21]`.\n4. Split-Apply-Combine with GroupBy: `df.groupby('dept')['salary'].agg(['mean', 'count'])` partitions data, applies reductions, and stitches summary results together.",
                                        "analogy": "`loc` is calling people by their names; `iloc` is calling them by their seat numbers in the room.",
                                        "example_code_or_text": "# Complex filtering & aggregation:\nimport pandas as pd\ndf = pd.read_csv('employees.csv')\n# Filter active engineering employees and compute mean salary\neng_avg = df.loc[(df['dept'] == 'Eng') & (df['active'] == True), 'salary'].mean()\n# Group by department and role\nsummary = df.groupby(['dept', 'role'])['salary'].agg(['mean', 'std'])",
                                        "edge_cases": ["SettingWithCopyWarning when modifying slices without .copy()"]
                                    },
                                    "advanced": {
                                        "summary": "Memory optimization, categorical dtypes, vectorization, and method chaining.",
                                        "explanation": "Standard string columns default to `object` dtype (Python pointers), consuming massive RAM and killing CPU cache locality. Converting low-cardinality strings to `category` dtype reduces memory footprints by up to 90%. Avoid looping through rows (`iterrows`): always use vectorized NumPy operations or `.apply()` only when vectorization is mathematically impossible.",
                                        "analogy": "Instead of inspecting each egg in a crate one by one, weighing the whole crate at once on an industrial scale.",
                                        "example_code_or_text": "# Memory optimization pipeline:\ndf['category_col'] = df['category_col'].astype('category')\ndf['id'] = pd.to_numeric(df['id'], downcast='unsigned')",
                                        "edge_cases": ["NaN propagation during arithmetic reductions", "Index alignment mismatches during Series addition"]
                                    }
                                },
                                "worked_example": {
                                    "problem": "Given a DataFrame `sales` with columns `['store_id', 'region', 'revenue', 'returns']`, compute the net profit (`revenue - returns`) per `region` for regions with more than 10 stores.",
                                    "steps": [
                                        "Step 1: Calculate net profit column: `sales['net_profit'] = sales['revenue'] - sales['returns']`.",
                                        "Step 2: Group by region and aggregate both total net profit and store count: `reg_stats = sales.groupby('region').agg(total_profit=('net_profit', 'sum'), store_count=('store_id', 'count'))`.",
                                        "Step 3: Filter for regions with > 10 stores: `filtered = reg_stats[reg_stats['store_count'] > 10]`.",
                                        "Step 4: Output results sorted descending by profit: `filtered.sort_values(by='total_profit', ascending=False)`."
                                    ]
                                },
                                "visual_component": {
                                    "title": "DataFrame Split-Apply-Combine GroupBy Flow",
                                    "description": "Diagram illustrating splitting rows by key, computing aggregate statistics, and combining into a result DataFrame.",
                                    "render_type": "dataframe_table"
                                },
                                "try_it_yourself": {
                                    "prompt": "What is the difference between `df.loc[0:2]` and `df.iloc[0:2]` if the DataFrame has a standard default integer index?",
                                    "hint": "Think about inclusivity of endpoints in label-based indexing versus Python slice indexing.",
                                    "solution": "`df.loc[0:2]` includes labels 0, 1, and 2 (3 rows total) because `loc` is inclusive of endpoints! `df.iloc[0:2]` follows standard Python slice semantics, returning indices 0 and 1 (2 rows total)."
                                },
                                "key_takeaways": [
                                    "A DataFrame is a 2D tabular structure composed of 1D Series columns.",
                                    "`loc` accesses data by labels (inclusive); `iloc` accesses data by zero-based integer positions (exclusive).",
                                    "Boolean indexing enables expressive multi-condition filtering with `&` (AND) and `|` (OR).",
                                    "`groupby()` implements the split-apply-combine paradigm for aggregated data summaries."
                                ]
                            },
                            "knowledge_checks": [
                                {
                                    "id": "kc-pd-1",
                                    "question": "Which indexing method in Pandas uses row and column names (labels) rather than integer positions?",
                                    "options": ["iloc", "loc", "iat", "index_at"],
                                    "correct_index": 1,
                                    "explanation": "`loc` is label-based indexing, allowing access via row index names and column header strings.",
                                    "concept_tested": "loc vs iloc Indexing in Pandas",
                                    "order_index": 1
                                },
                                {
                                    "id": "kc-pd-2",
                                    "question": "When filtering a Pandas DataFrame on multiple conditions, which bitwise operator represents logical AND?",
                                    "options": ["and", "&", "&&", "AND"],
                                    "correct_index": 1,
                                    "explanation": "Pandas requires bitwise operators (`&` for AND, `|` for OR) because Python's built-in `and`/`or` keywords cannot evaluate array-wise boolean masks.",
                                    "concept_tested": "Pandas Boolean Mask Filtering",
                                    "order_index": 2
                                },
                                {
                                    "id": "kc-pd-3",
                                    "question": "What common warning is raised in Pandas when attempting to assign a value to a sliced view of a DataFrame?",
                                    "options": ["DeprecationWarning", "SettingWithCopyWarning", "DataTruncationWarning", "IndexOutOfBoundsException"],
                                    "correct_index": 1,
                                    "explanation": "`SettingWithCopyWarning` alerts developers that they may be modifying a temporary view rather than the original underlying DataFrame.",
                                    "concept_tested": "SettingWithCopyWarning in Pandas",
                                    "order_index": 3
                                }
                            ]
                        }
                    ]
                }
            ]
        }
    },

    # -------------------------------------------------------------------------
    # 7. Matrices & Linear Algebra (Added to Mathematics)
    # -------------------------------------------------------------------------
    {
        "course_id": "course-mathematics",
        "subject": {
            "id": "subj-linear-algebra",
            "title": "Linear Algebra & Vector Spaces",
            "description": "Matrix operations, determinants, linear transformations, eigenvalues, and dimensionality reduction.",
            "icon": "fas fa-vector-square",
            "order_index": 2,
            "modules": [
                {
                    "id": "mod-matrices",
                    "title": "Matrix Operations & Coordinate Spaces",
                    "description": "Multiplication properties, determinants, inverses, and linear transformations.",
                    "order_index": 1,
                    "topics": [
                        {
                            "id": "topic-matrices",
                            "slug": "matrices-and-linear-transformations",
                            "title": "Matrices & Linear Transformations",
                            "summary": "Understand matrix multiplication, determinants, invertible transformations, and eigenvalue decompositions essential for graphics and ML.",
                            "est_minutes": 25,
                            "difficulty": "Intermediate",
                            "visual_type": "matrix_grid",
                            "visual_data": """[Rotation Transformation]
┌ cos(θ)  -sin(θ) ┐ ┌ x ┐   ┌ x·cos(θ) - y·sin(θ) ┐
└ sin(θ)   cos(θ) ┘ └ y ┘ = └ x·sin(θ) + y·cos(θ) ┘
        A             v                v'
Determinant det(A) = cos²(θ) + sin²(θ) = 1 (Preserves area)""",
                            "content": {
                                "what_is_it": "A Matrix is a rectangular array of numbers arranged in rows and columns. Geometrically, a matrix represents a Linear Transformation of space—a function that maps vectors to vectors while keeping the origin fixed and grid lines straight and evenly spaced.",
                                "why_it_matters": "Linear algebra is the foundational mathematical language of 3D computer graphics, neural networks (weights are matrices; forward propagation is matrix multiplication), Principal Component Analysis (PCA), and quantum computing.",
                                "explanations": {
                                    "beginner": {
                                        "summary": "Rules for stretching, rotating, and scaling space.",
                                        "explanation": "Think of a sheet of rubber with a grid drawn on it. If you stretch the sheet horizontally, rotate it by 45 degrees, or squash it vertically without curving the lines, that movement is completely described by a 2x2 matrix. Multiplying a vector by that matrix tells you where any point lands after the stretch.",
                                        "analogy": "Applying a visual camera lens filter that rotates and zooms an entire image uniformly.",
                                        "example_code_or_text": "import numpy as np\n# Scaling matrix by factor 2:\nA = np.array([[2, 0], [0, 2]])\nv = np.array([3, 4])\nprint(A @ v) # [6, 8]",
                                        "edge_cases": ["Multiplying matrices where columns of A != rows of B (undefined)"]
                                    },
                                    "intermediate": {
                                        "summary": "Matrix multiplication, determinants, and matrix inverses.",
                                        "explanation": "1. Matrix Multiplication (A · B): The (i, j) element is the dot product of row i from A and column j from B. Matrix multiplication is associative (A(BC) = (AB)C) but NOT commutative (AB != BA in general).\n2. Determinant: Measures how much the transformation scales area/volume. If det(A) = 0, the transformation squashes space into a lower dimension (e.g. 2D plane into a 1D line), meaning the matrix has NO inverse (singular).\n3. Inverse (A^-1): Reverses the transformation such that A · A^-1 = I (Identity matrix).",
                                        "analogy": "A determinant is an area multiplier: a determinant of 3 triples the area of shapes; a determinant of 0 flattens everything onto a line.",
                                        "example_code_or_text": "import numpy as np\nA = np.array([[1, 2], [3, 4]])\ndet = np.linalg.det(A) # -2.0 (Non-zero, so invertible)\nA_inv = np.linalg.inv(A)\nprint(A @ A_inv) # Identity [[1, 0], [0, 1]]",
                                        "edge_cases": ["Singular matrices with det = 0 cannot be inverted"]
                                    },
                                    "advanced": {
                                        "summary": "Eigenvalues, eigenvectors, and Singular Value Decomposition (SVD).",
                                        "explanation": "For a square matrix A, an Eigenvector v is a vector whose direction is unchanged by the transformation, only scaled by a scalar factor λ (the Eigenvalue): A·v = λ·v. Eigenvalues and eigenvectors form the mathematical basis of PCA (finding axes of maximal variance in data) and PageRank (ranking web pages via the principal eigenvector of transition matrices).",
                                        "analogy": "The axis of rotation of a spinning globe: every other point moves in circles, but points along the axis stay pointing in the same direction.",
                                        "example_code_or_text": "# Eigendecomposition in NumPy:\nvals, vecs = np.linalg.eig(np.array([[2, 0], [0, 3]]))\n# vals: [2., 3.], vecs: standard basis unit vectors",
                                        "edge_cases": ["Defective matrices lacking a complete basis of eigenvectors"]
                                    }
                                },
                                "worked_example": {
                                    "problem": "Given matrix A = [[3, 2], [1, 4]], compute the determinant and determine if the matrix is invertible.",
                                    "steps": [
                                        "Step 1: Formula for 2x2 determinant of [[a, b], [c, d]] is det(A) = ad - bc.",
                                        "Step 2: Substitute values: a=3, b=2, c=1, d=4.",
                                        "Step 3: Compute: det(A) = (3 * 4) - (2 * 1) = 12 - 2 = 10.",
                                        "Step 4: Conclusion: Because det(A) = 10 != 0, the matrix is non-singular and invertible."
                                    ]
                                },
                                "visual_component": {
                                    "title": "Linear Transformation of 2D Basis Vectors",
                                    "description": "Grid diagram showing unit basis vectors i-hat [1, 0] and j-hat [0, 1] mapped to transformed coordinates.",
                                    "render_type": "matrix_grid"
                                },
                                "try_it_yourself": {
                                    "prompt": "If a 2x2 matrix has a determinant of 0, what does that imply about the system of equations it represents?",
                                    "hint": "What does squashing a 2D plane into a line mean for unique intersections?",
                                    "solution": "It implies the equations are linearly dependent! The matrix has no inverse, and the system has either zero solutions (parallel lines that never intersect) or infinitely many solutions (coincident lines)."
                                },
                                "key_takeaways": [
                                    "A matrix represents a linear transformation mapping input vectors to output vectors.",
                                    "Matrix multiplication AB represents composing transformation B followed by A; it is generally non-commutative.",
                                    "The determinant measures the scaling factor of area/volume; det(A) = 0 means the matrix is singular.",
                                    "Eigenvectors are vectors that experience only uniform scaling (by eigenvalue λ) under transformation A."
                                ]
                            },
                            "knowledge_checks": [
                                {
                                    "id": "kc-mat-1",
                                    "question": "If matrix A has dimension 3x2 and matrix B has dimension 2x4, what is the dimension of the product AB?",
                                    "options": ["2x2", "3x4", "4x3", "Multiplication is undefined"],
                                    "correct_index": 1,
                                    "explanation": "Multiplying an (m x k) matrix by a (k x n) matrix produces an (m x n) matrix. Here, (3x2) * (2x4) = (3x4).",
                                    "concept_tested": "Matrix Dimension Compatibility",
                                    "order_index": 1
                                },
                                {
                                    "id": "kc-mat-2",
                                    "question": "What geometric meaning does a matrix determinant of zero represent?",
                                    "options": ["The transformation doubles the area of all shapes", "The transformation squashes the space into a lower dimension, making it non-invertible", "The matrix only rotates vectors without scaling", "The matrix is the identity matrix"],
                                    "correct_index": 1,
                                    "explanation": "A determinant of zero means the transformation collapses area/volume to zero (squashing 2D to 1D, or 3D to 2D), so it cannot be uniquely reversed.",
                                    "concept_tested": "Zero Determinant Geometric Meaning",
                                    "order_index": 2
                                },
                                {
                                    "id": "kc-mat-3",
                                    "question": "What is an eigenvector of a square matrix A?",
                                    "options": ["A vector with all elements equal to zero", "A non-zero vector whose direction does not change when multiplied by A, only scaled by factor λ", "The row with the largest values in matrix A", "A vector perpendicular to all columns"],
                                    "correct_index": 1,
                                    "explanation": "By definition, Av = λv. An eigenvector v maintains its span (direction), scaled only by eigenvalue λ.",
                                    "concept_tested": "Eigenvector Definition",
                                    "order_index": 3
                                }
                            ]
                        }
                    ]
                }
            ]
        }
    },

    # -------------------------------------------------------------------------
    # 8. Aptitude: Percentages & Profit/Loss (Added to Aptitude)
    # -------------------------------------------------------------------------
    {
        "course_id": "course-aptitude",
        "subject": {
            "id": "subj-quant-arithmetic",
            "title": "Commercial Mathematics & Percentages",
            "description": "Decimal multipliers, percentage increase/decrease, profit and loss, marked price, and discount calculations.",
            "icon": "fas fa-percentage",
            "order_index": 2,
            "modules": [
                {
                    "id": "mod-percentages",
                    "title": "Commercial Calculations & Ratios",
                    "description": "Base values, multiplier methods, profit/loss percentages, and successive discounts.",
                    "order_index": 1,
                    "topics": [
                        {
                            "id": "topic-percentages",
                            "slug": "percentages-profit-and-loss",
                            "title": "Percentages, Multipliers, Profit & Loss",
                            "summary": "Master the decimal multiplier method for rapid mental calculations of percentage changes, cost price (CP), selling price (SP), profit margins, and successive discounts.",
                            "est_minutes": 20,
                            "difficulty": "Beginner",
                            "visual_type": "profit_loss_bar",
                            "visual_data": """Cost Price (CP: $100) ──[+20% Profit (x1.20)]──> Selling Price (SP: $120)
                                                       ▲
                                                [-20% Discount (x0.80)]
                                                       │
Marked Price (MP: $150) ───────────────────────────────┘""",
                            "content": {
                                "what_is_it": "A percentage expresses a number as a fraction of 100. Profit and Loss calculations quantify financial gains and markdowns relative to the original Cost Price (CP). The Decimal Multiplier method replaces clumsy multi-step arithmetic with direct single multiplications.",
                                "why_it_matters": "Quantitative aptitude tests for technical placements, campus recruitment, and MBA assessments heavily test percentages and profit/loss speed. In engineering, percentages measure performance optimization gains, latency reductions, and data compression ratios.",
                                "explanations": {
                                    "beginner": {
                                        "summary": "Using decimal multipliers to skip steps.",
                                        "explanation": "Instead of calculating 15% of $80 and adding it back ($80 + $12 = $92), multiply directly by 1.15 ($80 * 1.15 = $92). For a 20% discount, multiply directly by (1 - 0.20) = 0.80.",
                                        "analogy": "Scaling a volume slider: 1.0 is normal volume; 1.25 is 25% louder; 0.70 is 30% quieter.",
                                        "example_code_or_text": "# Multiplier shortcuts:\n# +20% -> * 1.20\n# -15% -> * 0.85\n# +5%  -> * 1.05\nprice = 250\nfinal_price = price * 1.20 * 0.85 # Successive +20% then -15%",
                                        "edge_cases": ["Applying discounts to Selling Price instead of Marked Price"]
                                    },
                                    "intermediate": {
                                        "summary": "Core formulas: Profit %, Loss %, Margin %, and Successive Discounts.",
                                        "explanation": "1. Profit = SP - CP (when SP > CP). Profit % = (Profit / CP) * 100.\n2. Loss = CP - SP (when CP > SP). Loss % = (Loss / CP) * 100.\nNote: Profit and loss percentages are ALWAYS calculated on Cost Price (CP), not Selling Price (SP), unless explicitly specified as 'Margin on Sales'.\n3. Successive discounts: Two successive discounts of d1% and d2% do NOT equal (d1 + d2)%. The net discount = [d1 + d2 - (d1 * d2 / 100)]%.",
                                        "analogy": "Taking a 50% discount on an item, then an extra 50% off the clearance price: you pay 25% of original, not 0% (free).",
                                        "example_code_or_text": "cp = 400\nsp = 500\nprofit_pct = ((sp - cp) / cp) * 100 # 25.0%\n# Successive 20% and 10% discount:\nnet_discount = 20 + 10 - (20 * 10 / 100) # 28.0%",
                                        "edge_cases": ["Mistaking percentage points difference for percentage change"]
                                    },
                                    "advanced": {
                                        "summary": "Faulty weights, ratio bridging, and variable revenue equations.",
                                        "explanation": "A common placement problem involves dishonest shopkeepers who claim to sell at cost price but use a false weight (e.g. 900g instead of 1000g). The profit is calculated on what the seller actually gives (the true cost): Profit % = (Error / (True Value - Error)) * 100. For 900g given for 1000g: (100 / 900) * 100 = 11.11% profit.",
                                        "analogy": "Diluting 9 parts milk with 1 part water: profit is 1 part gain over 9 parts cost.",
                                        "example_code_or_text": "def faulty_weight_profit(claimed_grams, actual_grams):\n    error = claimed_grams - actual_grams\n    return (error / actual_grams) * 100",
                                        "edge_cases": ["Compounding inflation percentages over non-integer time periods"]
                                    }
                                },
                                "worked_example": {
                                    "problem": "An item is marked at $500. A shopkeeper offers two successive discounts of 20% and 10%, and still makes a profit of 20%. Find the Cost Price of the item.",
                                    "steps": [
                                        "Step 1: Calculate the effective selling price after successive discounts:\nSP = 500 * (1 - 0.20) * (1 - 0.10) = 500 * 0.80 * 0.90 = $360.",
                                        "Step 2: We know the shopkeeper makes 20% profit on CP:\nSP = CP * 1.20.",
                                        "Step 3: Solve for CP:\n360 = CP * 1.20 => CP = 360 / 1.20 = $300.",
                                        "Step 4: Check: CP $300 + 20% ($60) = $360. Correct."
                                    ]
                                },
                                "visual_component": {
                                    "title": "Cost Price, Markup, Discount & Selling Price Architecture",
                                    "description": "Flowchart showing relationship between CP, Markup, Marked Price (MP), Discount, and Selling Price (SP).",
                                    "render_type": "profit_loss_bar"
                                },
                                "try_it_yourself": {
                                    "prompt": "If a shirt's price is increased by 25% and then decreased by 20%, what is the net percentage change in price?",
                                    "hint": "Use multipliers: (1 + 0.25) * (1 - 0.20).",
                                    "solution": "0% change (price returns to original)! 1.25 * 0.80 = 1.00. The shirt costs the exact same as it did originally."
                                },
                                "key_takeaways": [
                                    "Always use decimal multipliers for speed (+x% -> 1 + x/100; -x% -> 1 - x/100).",
                                    "Profit and loss percentages are calculated on Cost Price (CP) unless stated otherwise.",
                                    "Successive discounts of a% and b% equal a net discount of (a + b - ab/100)%.",
                                    "Markup is calculated on Cost Price; Discount is calculated on Marked Price."
                                ]
                            },
                            "knowledge_checks": [
                                {
                                    "id": "kc-pct-1",
                                    "question": "What is the single decimal multiplier used to directly calculate a 15% discount on an item?",
                                    "options": ["0.15", "0.85", "1.15", "0.75"],
                                    "correct_index": 1,
                                    "explanation": "A 15% discount means paying (100% - 15%) = 85% of the original price, so the multiplier is 0.85.",
                                    "concept_tested": "Decimal Multiplier for Discount",
                                    "order_index": 1
                                },
                                {
                                    "id": "kc-pct-2",
                                    "question": "What is the net equivalent discount of two successive discounts of 20% and 20%?",
                                    "options": ["40%", "36%", "32%", "38%"],
                                    "correct_index": 1,
                                    "explanation": "Net discount = 20 + 20 - (20 * 20 / 100) = 40 - 4 = 36% (or via multipliers: 1 - (0.8 * 0.8) = 1 - 0.64 = 0.36 = 36%).",
                                    "concept_tested": "Successive Discounts Calculation",
                                    "order_index": 2
                                },
                                {
                                    "id": "kc-pct-3",
                                    "question": "If an article bought for $80 is sold for $100, what is the profit percentage?",
                                    "options": ["20.0%", "25.0%", "15.0%", "12.5%"],
                                    "correct_index": 1,
                                    "explanation": "Profit = $100 - $80 = $20. Profit % = (Profit / CP) * 100 = (20 / 80) * 100 = 25.0%.",
                                    "concept_tested": "Profit Percentage on Cost Price",
                                    "order_index": 3
                                }
                            ]
                        }
                    ]
                }
            ]
        }
    },

    # -------------------------------------------------------------------------
    # 9. Professional Communication: STAR Method (Added to English)
    # -------------------------------------------------------------------------
    {
        "course_id": "course-english",
        "subject": {
            "id": "subj-interview-communication",
            "title": "Professional Communication & Interview Frameworks",
            "description": "Structured verbal frameworks, behavioral interview excellence, concise technical explanations, and leadership storytelling.",
            "icon": "fas fa-comments",
            "order_index": 2,
            "modules": [
                {
                    "id": "mod-behavioral",
                    "title": "Behavioral & Competency Interviews",
                    "description": "The STAR framework, quantifiable business impact, and answering conflict/failure prompts.",
                    "order_index": 1,
                    "topics": [
                        {
                            "id": "topic-star-method",
                            "slug": "star-interview-methodology",
                            "title": "The STAR Method for Engineering Behavioral Interviews",
                            "summary": "Master the Situation, Task, Action, Result (STAR) framework to structure compelling, evidence-based answers for top-tier technical and leadership interviews.",
                            "est_minutes": 20,
                            "difficulty": "Beginner",
                            "visual_type": "star_breakdown",
                            "visual_data": """[S] Situation  ──> Context: Company, role, baseline metrics, problem constraint (15% time)
[T] Task       ──> Your explicit ownership: What were YOU responsible for solving? (15% time)
[A] Action     ──> Technical depth: Specific decisions, trade-offs, architecture chosen (50% time)
[R] Result     ──> Quantifiable impact: Latency dropped 40%, saved $50k/mo, zero downtime (20% time)""",
                            "content": {
                                "what_is_it": "The STAR method is a structured four-part storytelling framework (Situation, Task, Action, Result) designed to answer behavioral interview questions (e.g. 'Tell me about a time you handled a production outage or resolved a team disagreement').",
                                "why_it_matters": "Top tech companies (Google, Amazon, Meta, Microsoft) use behavioral interviews to evaluate engineering judgment, ownership, and collaboration. Unstructured candidates ramble or say 'we'; STAR keeps answers concise, focused on personal contribution ('I'), and backed by measurable outcomes.",
                                "explanations": {
                                    "beginner": {
                                        "summary": "A four-step story with a clear hero and ending.",
                                        "explanation": "1. Situation: Set the scene briefly (don't spend 5 minutes on background).\n2. Task: State the challenge and what you personally needed to achieve.\n3. Action: Detail what YOU did (technologies used, steps taken, hurdles cleared).\n4. Result: Show the outcome with numbers, metrics, or lessons learned.",
                                        "analogy": "A headline news report: where it happened, the crisis, the emergency response, and the final resolution.",
                                        "example_code_or_text": "Good: 'Our checkout service was failing 5% of transactions during Black Friday (S). I was tasked with diagnosing the bottleneck under a 2-hour deadline (T). I profiled database queries, identified an unindexed foreign key in the orders table, and added a compound index with zero downtime (A). Checkout failure rate plummeted to 0.01% and saved an estimated $120,000 in lost revenue (R).'",
                                        "edge_cases": ["Spending 80% of time explaining the Situation and running out of time for Action and Result"]
                                    },
                                    "intermediate": {
                                        "summary": "Ownership ('I' vs 'We') and quantifiable metric formulation.",
                                        "explanation": "The most common flaw in behavioral interviews is the passive 'we'. Interviewers hire you, not your former team. Distinguish between team initiatives and your specific intellectual contribution.\n\nTime allocation rule:\n- Situation: ~15-20%\n- Task: ~10-15%\n- Action: ~50-55% (Core technical depth)\n- Result: ~15-20% (Numbers, percentages, business impact)",
                                        "analogy": "Directing a spotlight: illuminate the ensemble cast briefly, then keep the bright beam fixed on the lead actor.",
                                        "example_code_or_text": "# Checklist for strong STAR answers:\n# [x] Identifies specific role & constraint\n# [x] Uses 'I decided', 'I analyzed', 'I refactored'\n# [x] Highlights engineering tradeoffs considered\n# [x] Concludes with tangible metric (% or $ or ms)",
                                        "edge_cases": ["Claiming credit for someone else's architecture decisions", "Vague results like 'the client was really happy'"]
                                    },
                                    "advanced": {
                                        "summary": "Handling failure prompts (STAR-L) and executive retrospectives.",
                                        "explanation": "For questions like 'Tell me about a project that failed or a mistake you made', append an 'L' (Learning/Reflection). High-level engineers acknowledge errors forthrightly, describe root cause analysis (5 Whys), explain corrective actions, and highlight the automated guardrail (CI test, linter, architectural invariant) they instituted to make that failure impossible in the future.",
                                        "analogy": "An aircraft crash investigation: discovering the black box fault and redesigning the pilot checklist for all future flights.",
                                        "example_code_or_text": "# STAR-L Failure Template:\n# S: Deployed schema migration without locking awareness\n# T: Restore production availability within SLA\n# A: Executed rollback, patched code, conducted blameless post-mortem\n# R: Resolved in 8 minutes; recovered 100% of queued events\n# L: Enforced pg_dump dry-runs and automated lock timeout guards in CI",
                                        "edge_cases": ["Choosing a fake weakness ('I'm too much of a perfectionist') which signals lack of self-awareness"]
                                    }
                                },
                                "worked_example": {
                                    "problem": "An interviewer asks: 'Tell me about a time you had to deal with an ambiguous technical requirement.' Structure a model response using STAR.",
                                    "steps": [
                                        "Situation: 'At my previous internship, the product manager requested a feature to 'make resume parsing faster' without specific latency SLAs or error tolerance thresholds.'",
                                        "Task: 'I needed to translate that vague request into measurable technical requirements and deliver a benchmarked solution.'",
                                        "Action: 'I instrumented the existing pipeline with OpenTelemetry to establish a baseline: p95 latency was 4.2 seconds. I interviewed the PM to identify user drop-off points, agreeing on a target SLA of < 1.5 seconds. I then refactored the sequential OCR extraction to process pages asynchronously via Celery workers.'",
                                        "Result: 'P95 latency dropped from 4.2s to 1.1s (a 73% improvement), and intake drop-offs decreased by 22% during our pilot launch.'"
                                    ]
                                },
                                "visual_component": {
                                    "title": "STAR Response Time Allocation Chart",
                                    "description": "Visual breakdown of recommended interview speech time across Situation, Task, Action, and Result.",
                                    "render_type": "star_breakdown"
                                },
                                "try_it_yourself": {
                                    "prompt": "If your project succeeded but you don't have hard revenue figures, how can you still provide a strong 'Result' in STAR?",
                                    "hint": "Think of non-monetary engineering metrics (latency, crash rates, test coverage, manual hours saved).",
                                    "solution": "Use technical and operational metrics! Examples: reduction in API response times (ms), decrease in bug reports (%), test coverage increase (from 50% to 90%), or engineering hours saved per week through automation."
                                },
                                "key_takeaways": [
                                    "STAR stands for Situation, Task, Action, and Result.",
                                    "Spend at least 50% of your time on the Action: what you specifically engineered and why.",
                                    "Always quantify the Result with metrics, percentages, or time saved.",
                                    "For failure questions, use STAR-L (Learning) to show mature engineering reflection and automated prevention."
                                ]
                            },
                            "knowledge_checks": [
                                {
                                    "id": "kc-star-1",
                                    "question": "What percentage of an interview answer should typically be dedicated to the 'Action' phase in the STAR framework?",
                                    "options": ["10-15%", "25-30%", "50-60%", "90-100%"],
                                    "correct_index": 2,
                                    "explanation": "The Action section is where you showcase your technical skill, decision-making, and problem-solving. It should occupy about 50-60% of your response time.",
                                    "concept_tested": "STAR Time Allocation Principle",
                                    "order_index": 1
                                },
                                {
                                    "id": "kc-star-2",
                                    "question": "What is the primary danger of using the pronoun 'We' excessively during a behavioral interview?",
                                    "options": ["It makes the candidate look too aggressive", "It obscures what the candidate individually contributed versus what the team did", "It takes too long to pronounce", "It causes technical interviewers to think you don't know Git"],
                                    "correct_index": 1,
                                    "explanation": "Excessive 'We' prevents interviewers from assessing your individual contributions, decision-making, and ownership.",
                                    "concept_tested": "Individual Ownership in Behavioral Interviews",
                                    "order_index": 2
                                },
                                {
                                    "id": "kc-star-3",
                                    "question": "What is the recommended fifth step ('L') when answering questions about past failures or mistakes?",
                                    "options": ["Liability: blaming a third-party vendor", "Learning: explaining root causes and preventative mechanisms implemented", "Litigation: legal disclaimers", "Leaving: changing employers"],
                                    "correct_index": 1,
                                    "explanation": "STAR-L appends 'Learning' (or reflection), demonstrating that you conducted a post-mortem and put automated safeguards in place to prevent recurrence.",
                                    "concept_tested": "STAR-L Learning and Reflection",
                                    "order_index": 3
                                }
                            ]
                        }
                    ]
                }
            ]
        }
    }
]

# Merge Milestone 5+ Comprehensive Aptitude & English Expansion
try:
    from services.study_center.curriculum_aptitude_english import APTITUDE_ENGLISH_EXPANSION
    EXPANDED_COURSES_DATA.extend(APTITUDE_ENGLISH_EXPANSION)
except Exception:
    pass
