from datetime import date, datetime, timedelta
from sqlalchemy.orm import Session

from app.models import Deadline, Module, PlannerTask, StudyLog, Subject, Topic, User

# Sample VTU 2025 Scheme Semester 3 CSE Syllabus extracted from the attached PDF
VTU_SEM3_SYLLABUS = [
    {
        "code": "1BMATCS301",
        "name": "Probability, Distributions and Statistics",
        "subject_type": "theory",
        "credits": 4,
        "semester": 3,
        "scheme": "2025",
        "color": "#6366f1",
        "exam_offset_days": 28,
        "modules": [
            {
                "number": 1,
                "title": "Module 1: Modular Arithmetic",
                "module_type": "module",
                "target_hours": 8,
                "topics": [
                    ("Introduction of modular arithmetic & CSE applications", "easy"),
                    ("Introduction to Congruences & Linear Congruences", "medium"),
                    ("The Remainder theorem & Solving Polynomials", "medium"),
                    ("Linear Diophantine Equation & System of Linear Congruences", "hard"),
                    ("Euler's Theorem, Wilson Theorem & Fermat's Little Theorem", "hard"),
                    ("Applications of Congruences – RSA Algorithm", "hard"),
                ],
            },
            {
                "number": 2,
                "title": "Module 2: Statistics",
                "module_type": "module",
                "target_hours": 8,
                "topics": [
                    ("Principles of least squares", "easy"),
                    ("Curve fitting: y = a + bx, y = a + bx + cx², y = axᵇ", "medium"),
                    ("Correlation & Coefficient of correlation", "medium"),
                    ("Lines of regression & Angle between regression lines", "medium"),
                    ("Rank correlation", "easy"),
                ],
            },
            {
                "number": 3,
                "title": "Module 3: Probability Distributions",
                "module_type": "module",
                "target_hours": 9,
                "topics": [
                    ("Review of basic probability theory", "easy"),
                    ("Random variables (discrete & continuous), PMF & PDF", "medium"),
                    ("Mathematical expectation: mean and variance", "medium"),
                    ("Binomial distribution & derivations (mean, SD)", "hard"),
                    ("Poisson distribution & derivations (mean, SD)", "hard"),
                    ("Normal distribution problems", "hard"),
                ],
            },
            {
                "number": 4,
                "title": "Module 4: Joint Probability Distribution & Markov Chains",
                "module_type": "module",
                "target_hours": 8,
                "topics": [
                    ("Joint probability distribution for two discrete random variables", "medium"),
                    ("Expectation, covariance and correlation of joint RVs", "medium"),
                    ("Markov Chain: Stochastic Process & Probability Vectors", "medium"),
                    ("Stochastic matrices & Regular stochastic matrices", "medium"),
                    ("Higher transition probabilities & Stationary distribution", "hard"),
                ],
            },
            {
                "number": 5,
                "title": "Module 5: Statistical Inference",
                "module_type": "module",
                "target_hours": 9,
                "topics": [
                    ("Sampling distribution, standard error & levels of significance", "easy"),
                    ("Testing of hypothesis, confidence limits & Central Limit Theorem", "medium"),
                    ("Test of significance for large samples (mean, proportion)", "medium"),
                    ("Comparison of large samples (mean, proportion)", "medium"),
                    ("Small sample tests: Student's t-distribution", "hard"),
                    ("Chi-square distribution as a test of goodness of fit", "hard"),
                ],
            },
            {
                "number": 6,
                "title": "Tutorial Component (14 Problem Sets)",
                "module_type": "tutorial",
                "target_hours": 28,
                "topics": [
                    ("Practice problems on linear congruences & Diophantine equations", "medium"),
                    ("Practice problems on Euler, Wilson & Fermat theorems", "hard"),
                    ("Practice problems on curve fitting, correlation & regression", "medium"),
                    ("Practice problems on Binomial, Poisson & Normal distributions", "medium"),
                    ("Practice problems on Markov chains & large/small sample tests", "hard"),
                ],
            },
        ],
    },
    {
        "code": "1BCS302",
        "name": "Object Oriented Programming with Java",
        "subject_type": "ipcc",
        "credits": 4,
        "semester": 3,
        "scheme": "2025",
        "color": "#10b981",
        "exam_offset_days": 31,
        "modules": [
            {
                "number": 1,
                "title": "Module 1: An Overview of Java, Data Types, Operators & Control",
                "module_type": "module",
                "target_hours": 9,
                "topics": [
                    ("OOP Paradigms, Abstraction, Three OOP Principles & Lexical Issues", "easy"),
                    ("Primitive Types, Variables, Type Conversion, Casting & Arrays", "easy"),
                    ("Arithmetic, Relational, Boolean Logical, Ternary ? & Precedence", "easy"),
                    ("Selection Statements (if, switch) & Iteration (while, for, for-each)", "medium"),
                    ("Jump Statements (break, continue, return)", "easy"),
                ],
            },
            {
                "number": 2,
                "title": "Module 2: Introducing Classes & Methods",
                "module_type": "module",
                "target_hours": 8,
                "topics": [
                    ("Class Fundamentals, Objects, Reference Variables & Constructors", "easy"),
                    ("'this' Keyword & Garbage Collection", "medium"),
                    ("Method Overloading, Objects as Parameters & Returning Objects", "medium"),
                    ("Recursion, Access Control, static & final Keywords", "medium"),
                    ("Nested and Inner Classes", "hard"),
                ],
            },
            {
                "number": 3,
                "title": "Module 3: Inheritance, Packages & Interfaces",
                "module_type": "module",
                "target_hours": 9,
                "topics": [
                    ("Inheritance Basics, super, Multilevel Hierarchy & Constructors", "medium"),
                    ("Method Overriding, Dynamic Method Dispatch & Abstract Classes", "hard"),
                    ("Using final with Inheritance, var & The Object Class", "medium"),
                    ("Packages, Member Access & Importing Packages", "easy"),
                    ("Interfaces: Default, static & Private Interface Methods", "medium"),
                ],
            },
            {
                "number": 4,
                "title": "Module 4: Exceptions & Multithreaded Programming",
                "module_type": "module",
                "target_hours": 8,
                "topics": [
                    ("Exception Handling: try, catch, Multiple catch, Nested try", "medium"),
                    ("throw, throws, finally & Built-in Exceptions", "medium"),
                    ("Custom Exception Subclasses & Chained Exceptions", "hard"),
                    ("Java Thread Model, Main Thread & Creating Multiple Threads", "hard"),
                    ("isAlive(), join(), Thread Priorities & Thread States", "hard"),
                ],
            },
            {
                "number": 5,
                "title": "Module 5: Enumerations, Wrappers, Autoboxing & Generics",
                "module_type": "module",
                "target_hours": 8,
                "topics": [
                    ("Enumerations, values() and valueOf() Methods", "easy"),
                    ("Type Wrappers & Autoboxing/Unboxing in Expressions", "medium"),
                    ("Simple Generics Example & Two Type Parameters", "hard"),
                    ("General Form of a Generic Class", "hard"),
                ],
            },
            {
                "number": 6,
                "title": "Practical Component of IPCC (11 Lab Experiments)",
                "module_type": "practical",
                "target_hours": 28,
                "topics": [
                    ("Exp 1: Java program to add TWO matrices of order N", "easy"),
                    ("Exp 2: Stack class for max 10 integers with main method", "medium"),
                    ("Exp 3: Student class (USN, Name, Branch, Phone) for N students", "easy"),
                    ("Exp 4: Shape polymorphism (Circle, Triangle, Square)", "medium"),
                    ("Exp 5: Resizable interface implemented by Rectangle", "medium"),
                    ("Exp 6: Create package mypack and import in a class", "easy"),
                    ("Exp 7: Custom DivisionByZero exception (try/catch/throw/finally)", "medium"),
                    ("Exp 8: MyThread concurrent execution with super() constructor", "hard"),
                    ("Exp 9: Department enumeration using valueOf()", "easy"),
                    ("Exp 10: Marks wrapper objects & autoboxing average", "easy"),
                    ("Exp 11: IPCC Micro Project (Team of 2-3)", "hard"),
                ],
            },
        ],
    },
    {
        "code": "1BCS303",
        "name": "Digital Design and Computer Organization",
        "subject_type": "theory",
        "credits": 4,
        "semester": 3,
        "scheme": "2025",
        "color": "#f59e0b",
        "exam_offset_days": 34,
        "modules": [
            {
                "number": 1,
                "title": "Module 1: Boolean Algebra, Logic Gates & Minimization",
                "module_type": "module",
                "target_hours": 12,
                "topics": [
                    ("Basic Theorems & Properties of Boolean Algebra", "easy"),
                    ("Boolean Functions, Digital Logic Gates & Integrated Circuits", "easy"),
                    ("The Map Method & Four-Variable K-Map", "medium"),
                    ("Product of Sums Simplification & Don't-Care Conditions", "hard"),
                    ("NAND and NOR Implementation", "medium"),
                ],
            },
            {
                "number": 2,
                "title": "Module 2: Combinational & Synchronous Sequential Logic",
                "module_type": "module",
                "target_hours": 12,
                "topics": [
                    ("Analysis & Design Procedure of Combinational Circuits", "medium"),
                    ("Binary Adder – Subtractor Circuits", "medium"),
                    ("Decoders, Encoders & Multiplexers", "medium"),
                    ("Sequential Circuits & Storage Elements: Latches", "medium"),
                    ("Flip-Flops (SR, JK, D, T)", "hard"),
                ],
            },
            {
                "number": 3,
                "title": "Module 3: Basic Structure of Computers & Machine Instructions",
                "module_type": "module",
                "target_hours": 10,
                "topics": [
                    ("Functional Units, Basic Operational Concepts & Bus Structure", "easy"),
                    ("Processor Clock, Basic Performance Equation, CISC & RISC", "medium"),
                    ("Memory Location, Addresses & Memory Operations", "medium"),
                    ("Instruction Sequencing & Addressing Modes", "hard"),
                ],
            },
            {
                "number": 4,
                "title": "Module 4: Input/Output Organization & Memory System",
                "module_type": "module",
                "target_hours": 12,
                "topics": [
                    ("Accessing I/O Devices & Interrupt Hardware", "medium"),
                    ("Enabling/Disabling Interrupts & Handling Multiple Devices", "hard"),
                    ("Direct Memory Access (DMA) & Buses", "hard"),
                    ("Semiconductor RAM, ROM, Speed, Size & Cost", "medium"),
                    ("Cache Memories – Mapping Functions", "hard"),
                ],
            },
            {
                "number": 5,
                "title": "Module 5: Basic Processing Unit & Pipelining",
                "module_type": "module",
                "target_hours": 10,
                "topics": [
                    ("Execution of a Complete Instruction", "hard"),
                    ("Multiple Bus Organization & Hardwired Control", "hard"),
                    ("Pipelining: Basic Concepts & Role of Cache Memory", "hard"),
                    ("Pipeline Performance Analysis", "hard"),
                ],
            },
            {
                "number": 6,
                "title": "CCA Activity: Verilog HDL & Hardware Simulations",
                "module_type": "practical",
                "target_hours": 30,
                "topics": [
                    ("Verilog: 4-variable Boolean minimization & logic gate simulation", "medium"),
                    ("Verilog: 4-bit Binary Adder-Subtractor & Half/Full Adders", "medium"),
                    ("Verilog: De-Multiplexer & SR/JK/D Flip-Flops simulation", "hard"),
                    ("Hardware Study: CISC vs RISC, RAM/ROM organization & CPU monitor", "easy"),
                ],
            },
        ],
    },
    {
        "code": "1BCS304",
        "name": "Operating Systems",
        "subject_type": "theory",
        "credits": 3,
        "semester": 3,
        "scheme": "2025",
        "color": "#ec4899",
        "exam_offset_days": 37,
        "modules": [
            {
                "number": 1,
                "title": "Module 1: Introduction & System Structures",
                "module_type": "module",
                "target_hours": 9,
                "topics": [
                    ("What Operating Systems Do & Computer System Organization", "easy"),
                    ("OS Structure, Operations, Process/Memory/Storage Management", "easy"),
                    ("User-OS Interface, System Calls & Types of System Calls", "medium"),
                    ("System Programs, OS Design, Implementation & Structure", "medium"),
                ],
            },
            {
                "number": 2,
                "title": "Module 2: Process Management, Threads & Scheduling",
                "module_type": "module",
                "target_hours": 8,
                "topics": [
                    ("Process Concept, Process Scheduling & Inter-process Communication", "medium"),
                    ("Multithreading Models, Thread Libraries & Threading Issues", "medium"),
                    ("CPU Scheduling Criteria & Scheduling Algorithms (FCFS, SJF, RR)", "hard"),
                    ("Thread Scheduling & Multiple-Processor Scheduling", "hard"),
                ],
            },
            {
                "number": 3,
                "title": "Module 3: Process Synchronization & Deadlocks",
                "module_type": "module",
                "target_hours": 9,
                "topics": [
                    ("Critical Section Problem & Peterson's Solution", "hard"),
                    ("Synchronization Hardware, Semaphores & Classical Problems", "hard"),
                    ("Deadlock System Model & Characterization", "medium"),
                    ("Deadlock Prevention, Avoidance (Banker's Algorithm) & Recovery", "hard"),
                ],
            },
            {
                "number": 4,
                "title": "Module 4: Memory & Virtual Memory Management",
                "module_type": "module",
                "target_hours": 8,
                "topics": [
                    ("Swapping & Contiguous Memory Allocation", "medium"),
                    ("Paging, Structure of Page Table & Segmentation", "hard"),
                    ("Demand Paging & Copy-on-Write", "hard"),
                    ("Page Replacement Algorithms, Frame Allocation & Thrashing", "hard"),
                ],
            },
            {
                "number": 5,
                "title": "Module 5: File System & Mass Storage Structure",
                "module_type": "module",
                "target_hours": 8,
                "topics": [
                    ("File Concept, Access Methods, Directory & Disk Structure", "easy"),
                    ("File System Mounting, Sharing & Implementation", "medium"),
                    ("Allocation Methods & Free Space Management", "medium"),
                    ("Disk Structure, Attachment, Disk Scheduling & Management", "medium"),
                ],
            },
            {
                "number": 6,
                "title": "CCA Activity: OS Concepts in C Programming",
                "module_type": "practical",
                "target_hours": 30,
                "topics": [
                    ("C Program: Process system calls (fork, exec, wait)", "medium"),
                    ("C Program: CPU Scheduling (FCFS, SJF, Round Robin, Priority)", "hard"),
                    ("C Program: Producer-Consumer (Semaphores) & FIFO IPC", "hard"),
                    ("C Program: Banker's Algorithm & Contiguous Allocation", "hard"),
                    ("C Program: Page Replacement (FIFO, LRU) & SCAN Disk Scheduling", "medium"),
                ],
            },
        ],
    },
    {
        "code": "1BCS305",
        "name": "Data Structures and Applications",
        "subject_type": "theory",
        "credits": 3,
        "semester": 3,
        "scheme": "2025",
        "color": "#06b6d4",
        "exam_offset_days": 40,
        "modules": [
            {
                "number": 1,
                "title": "Module 1: Introduction, Arrays, Pointers & Sparse Matrices",
                "module_type": "module",
                "target_hours": 8,
                "topics": [
                    ("Data Structures Classifications (Primitive & Non-Primitive)", "easy"),
                    ("Pointers, Dynamic Memory Allocation & Dynamically Allocated Arrays", "medium"),
                    ("Structures, Unions & Polynomials Representation", "medium"),
                    ("Sparse Matrix Representation & Transposing a Matrix", "medium"),
                ],
            },
            {
                "number": 2,
                "title": "Module 2: Stacks & Queues",
                "module_type": "module",
                "target_hours": 8,
                "topics": [
                    ("Stack Definition, Operations & Array / Dynamic Array Stacks", "easy"),
                    ("Polish Notation & Infix to Postfix Conversion", "hard"),
                    ("Evaluation of Postfix Expression", "medium"),
                    ("Queues: Definition, Array Representation & Queue Operations", "easy"),
                ],
            },
            {
                "number": 3,
                "title": "Module 3: Circular Queues & Linked Lists",
                "module_type": "module",
                "target_hours": 9,
                "topics": [
                    ("Circular Queues using Dynamic Arrays, Multiple Stacks & Queues", "medium"),
                    ("Singly Linked Lists, Chains & Representing Chains in C", "medium"),
                    ("Linked Stacks and Queues & Additional List Operations", "medium"),
                    ("Sparse Matrix Linked Representation & Doubly Linked List", "hard"),
                ],
            },
            {
                "number": 4,
                "title": "Module 4: Trees & Binary Search Trees",
                "module_type": "module",
                "target_hours": 9,
                "topics": [
                    ("Trees Terminology, Binary Trees & Properties", "easy"),
                    ("Array & Linked Representation of Binary Trees", "medium"),
                    ("Binary Tree Traversals (Preorder, Inorder, Postorder) & Threaded BT", "hard"),
                    ("Binary Search Trees: Searching, Insertion, Deletion & Counting", "hard"),
                ],
            },
            {
                "number": 5,
                "title": "Module 5: Graphs, Hashing & Priority Queues",
                "module_type": "module",
                "target_hours": 8,
                "topics": [
                    ("The Graph Abstract Data Type & Elementary Graph Operations", "medium"),
                    ("Hashing: Introduction, Static Hashing & Dynamic Hashing", "hard"),
                    ("Single & Double-Ended Priority Queues", "medium"),
                    ("Leftist Trees", "hard"),
                ],
            },
        ],
    },
    {
        "code": "1BCSL306",
        "name": "Data Structures Laboratory",
        "subject_type": "practical",
        "credits": 1,
        "semester": 3,
        "scheme": "2025",
        "color": "#8b5cf6",
        "exam_offset_days": 22,
        "modules": [
            {
                "number": 1,
                "title": "Part A: Fixed Set of Experiments",
                "module_type": "practical",
                "target_hours": 14,
                "topics": [
                    ("Exp A1: Dynamic Book Record Management in C (create, display, search, issue, return)", "medium"),
                    ("Exp A2: Sparse Matrix Addition & Transpose in C", "medium"),
                    ("Exp A3: Menu-driven Array Stack of Integers (Push, Pop, Overflow/Underflow)", "easy"),
                    ("Exp A4: Printer Queue Simulation using Queue Data Structure", "easy"),
                    ("Exp A5: Polynomial Addition using Singly Circular Linked List (SCLL)", "hard"),
                    ("Exp A6: Binary Tree Level-Order Insertion & Pre/In/Postorder Traversals", "hard"),
                ],
            },
            {
                "number": 2,
                "title": "Part B: Open-Ended Experiments",
                "module_type": "practical",
                "target_hours": 14,
                "topics": [
                    ("Exp B1: Arithmetic Infix-to-Postfix Converter with Bracket Validation", "hard"),
                    ("Exp B2: University Student Record Manager using Linked Lists", "medium"),
                    ("Exp B3: Manufacturing Parts Repository (Optimal Search/Insert/Delete)", "medium"),
                    ("Exp B4: Hierarchical Data Key Manager (BST / Tree)", "hard"),
                    ("Exp B5: Employee Record Indexing & Department Lookup", "medium"),
                    ("Exp B6: City Road Connectivity Graph & Reachability Analyzer", "hard"),
                ],
            },
        ],
    },
    {
        "code": "1BCSL307A",
        "name": "Project Management (with Git)",
        "subject_type": "practical",
        "credits": 1,
        "semester": 3,
        "scheme": "2025",
        "color": "#14b8a6",
        "exam_offset_days": 20,
        "modules": [
            {
                "number": 1,
                "title": "Git Version Control Lab Experiments (1–12)",
                "module_type": "practical",
                "target_hours": 28,
                "topics": [
                    ("Exp 1: Git Init, Staging & Commit Workflow", "easy"),
                    ("Exp 2: Creating & Merging feature-branch into master", "easy"),
                    ("Exp 3: Stashing Changes & Switching Branches", "medium"),
                    ("Exp 4–6: Cloning, Fetching, Rebasing & Custom Merge Messages", "medium"),
                    ("Exp 7–8: Lightweight Tags (v1.0) & Cherry-Picking Commits", "medium"),
                    ("Exp 9–12: Inspecting History, Author/Date Filtering & git revert", "medium"),
                ],
            },
        ],
    },
    {
        "code": "1BAIL307A",
        "name": "Exploratory Data Analysis",
        "subject_type": "practical",
        "credits": 1,
        "semester": 3,
        "scheme": "2025",
        "color": "#3b82f6",
        "exam_offset_days": 24,
        "modules": [
            {
                "number": 1,
                "title": "EDA Python, NumPy, Pandas & Visualization Lab",
                "module_type": "practical",
                "target_hours": 28,
                "topics": [
                    ("Exp 1–2: Dataset Exploration & Descriptive Statistics (NumPy/Pandas)", "easy"),
                    ("Exp 3–5: Data Quality Audit, Missing Value Imputation & Deduplication", "medium"),
                    ("Exp 6–8: Filtering, Sorting, Grouping, Aggregation & EDA Report", "medium"),
                    ("Exp 9–11: Matplotlib/Seaborn Charts, Scatter/Line Plots & Correlation Heatmap", "medium"),
                    ("Exp 12: End-to-End Real-World EDA Micro-Project", "hard"),
                ],
            },
        ],
    },
    {
        "code": "1BCP308",
        "name": "Community Project / Societal Project",
        "subject_type": "project",
        "credits": 1,
        "semester": 3,
        "scheme": "2025",
        "color": "#ef4444",
        "exam_offset_days": 45,
        "modules": [
            {
                "number": 1,
                "title": "Project Identification, Survey & Planning (Weeks 1–6)",
                "module_type": "project",
                "target_hours": 10,
                "topics": [
                    ("Weeks 1–2: Team Formation & Local Societal Problem Identification", "easy"),
                    ("Weeks 3–4: Stakeholder Survey & Problem Statement Formulation", "medium"),
                    ("Weeks 5–6: Baseline Literature Review, Work Plan & Gantt Chart", "medium"),
                ],
            },
            {
                "number": 2,
                "title": "Design, Prototype, Field Demo & Viva (Weeks 7–15)",
                "module_type": "project",
                "target_hours": 20,
                "topics": [
                    ("Weeks 7–9: Feasibility Brainstorming, Solution Design & Data Analysis", "medium"),
                    ("Weeks 10–12: Prototype App Development, Testing & Field Demonstration", "hard"),
                    ("Weeks 13–15: Impact Documentation, Presentation Deck & Final Viva", "medium"),
                ],
            },
        ],
    },
]


def import_syllabus_payload(db: Session, user_id: int, subjects_data: list, mark_sample_progress: bool = False) -> list:
    """Persist structured subjects/modules/topics into the database for a user."""
    created_subjects = []
    today = date.today()
    for s_idx, s_data in enumerate(subjects_data):
        exam_dt = None
        if s_data.get("exam_offset_days"):
            exam_dt = today + timedelta(days=int(s_data["exam_offset_days"]))
        elif s_data.get("exam_date"):
            exam_dt = s_data["exam_date"]

        subj = Subject(
            user_id=user_id,
            code=s_data.get("code", f"SUBJ{s_idx + 1}"),
            name=s_data.get("name", "Untitled Subject"),
            subject_type=s_data.get("subject_type", "theory"),
            credits=int(s_data.get("credits", 3)),
            semester=int(s_data.get("semester", 3)),
            scheme=str(s_data.get("scheme", "2025")),
            color=s_data.get("color", "#6366f1"),
            exam_date=exam_dt,
            revision_status="first_pass" if (mark_sample_progress and s_idx < 3) else "not_started",
            personal_notes=(
                "Focus on RSA derivations and Markov stationary matrix examples before IA-1."
                if (mark_sample_progress and s_idx == 0)
                else ""
            ),
        )
        db.add(subj)
        db.flush()

        for m_idx, m_data in enumerate(s_data.get("modules", [])):
            mod = Module(
                subject_id=subj.id,
                number=int(m_data.get("number", m_idx + 1)),
                title=m_data.get("title", f"Module {m_idx + 1}"),
                module_type=m_data.get("module_type", "module"),
                target_hours=float(m_data.get("target_hours", 8.0)),
                order_index=int(m_data.get("order_index", m_idx + 1)),
            )
            db.add(mod)
            db.flush()

            for t_idx, t_raw in enumerate(m_data.get("topics", [])):
                if isinstance(t_raw, tuple):
                    t_title, t_diff = t_raw
                    est_hrs = 1.5
                else:
                    t_title = t_raw.get("title", "Untitled Topic")
                    t_diff = t_raw.get("difficulty", "medium")
                    est_hrs = float(t_raw.get("estimated_hours", 1.5))

                # Realistic initial progress for sample demonstration
                status = "not_started"
                completed = False
                completed_at = None
                rev = "none"
                if mark_sample_progress:
                    if m_idx == 0 and (s_idx in (0, 1, 2, 4, 5, 6)):
                        if t_idx < 3 or (s_idx in (1, 5, 6) and t_idx < 4):
                            status = "completed"
                            completed = True
                            completed_at = datetime.utcnow() - timedelta(days=(t_idx + 1))
                            rev = "revised" if t_idx == 0 else "none"
                        elif t_idx == 3:
                            status = "in_progress"
                            rev = "needs_revision"
                    elif m_idx == 1 and s_idx in (0, 1) and t_idx < 2:
                        status = "completed"
                        completed = True
                        completed_at = datetime.utcnow() - timedelta(days=1)

                topic = Topic(
                    module_id=mod.id,
                    subject_id=subj.id,
                    title=t_title,
                    difficulty=t_diff,
                    status=status,
                    is_completed=completed,
                    estimated_hours=est_hrs,
                    revision_status=rev,
                    order_index=t_idx + 1,
                    completed_at=completed_at,
                )
                db.add(topic)

        created_subjects.append(subj)
    db.flush()
    return created_subjects


def seed_demo_data_for_user(db: Session, user: User) -> None:
    """Populate a user account with VTU Sem 3 syllabus, logs, planner tasks, and deadlines."""
    subjects = import_syllabus_payload(db, user.id, VTU_SEM3_SYLLABUS, mark_sample_progress=True)
    if not subjects:
        return

    today = date.today()

    # Fetch a few topics per subject for realistic study logs
    def first_topic(subj_idx: int, mod_idx: int = 0):
        s = subjects[subj_idx]
        db.refresh(s)
        if s.modules and len(s.modules) > mod_idx and s.modules[mod_idx].topics:
            return s.modules[mod_idx], s.modules[mod_idx].topics[0]
        return None, None

    log_specs = [
        (0, 0, 9, 90, "completed", "Practiced modular congruence problems and Euclid's extended algorithm.", "Solved 12 Linear Diophantine problems", "Revise RSA key generation proof"),
        (1, 0, 8, 120, "completed", "Implemented Java class hierarchy, constructor chaining, and arrays.", "Completed Exp 1 & Exp 2 in IntelliJ", "Start Shape polymorphism lab"),
        (4, 0, 7, 75, "completed", "Reviewed dynamic memory allocation (malloc/calloc) and sparse matrix triplets.", "Implemented fast transpose in C", "Solve Polish notation examples"),
        (2, 0, 6, 85, "completed", "Solved 4-variable K-maps with don't-care conditions and NAND-only circuits.", "Verified 5 K-map reductions", "Practice POS simplification"),
        (5, 0, 5, 110, "completed", "Built Book Record Management & Array Stack C programs for DS Lab.", "Passed all test cases for Exp A1 & A3", "Write Polynomial SCLL code"),
        (0, 1, 4, 95, "in_progress", "Derived least-squares normal equations for linear and parabolic curves.", "Fitted y = a + bx + cx² dataset", "Complete rank correlation notes"),
        (6, 0, 3, 60, "completed", "Practiced git branch, stash, merge, and rebase workflows on test repo.", "Completed Git Lab Exps 1–4", "Review cherry-pick & revert"),
        (3, 0, 2, 80, "in_progress", "Studied OS system calls, process state transitions, and fork() semantics.", "Summarized Ch 1 & Ch 3 diagrams", "Simulate FCFS & Round Robin in C"),
        (1, 1, 1, 105, "completed", "Practiced method overloading, recursion, and nested/inner classes.", "Finished Module 2 examples", "Begin Inheritance & super()"),
        (0, 0, 0, 65, "in_progress", "Solved RSA encryption/decryption numericals for CIE IA-1 prep.", "Encrypted/decrypted 3 RSA examples", "Finish Module 1 Wilson theorem proof"),
    ]

    for subj_idx, mod_idx, days_ago, mins, status, notes, ach, pend in log_specs:
        if subj_idx >= len(subjects):
            continue
        mod, top = first_topic(subj_idx, mod_idx)
        db.add(
            StudyLog(
                user_id=user.id,
                subject_id=subjects[subj_idx].id,
                module_id=mod.id if mod else None,
                topic_id=top.id if top else None,
                study_date=today - timedelta(days=days_ago),
                duration_minutes=mins,
                status=status,
                notes=notes,
                achievements=ach,
                pending_tasks=pend,
            )
        )

    # Deadlines (Exams, IA Tests, Assignments)
    deadline_specs = [
        (0, "Internal Assessment Test 1 (IA-1): Modules 1 & 2", "ia_test", 6, "Covers Modular Arithmetic & Statistics"),
        (1, "Java IPCC Lab Evaluation – Experiments 1 to 6", "lab_test", 9, "Matrix, Stack, Student, Shape, Resizable & Package"),
        (4, "Competitive Coding Assignment (CCA-1)", "assignment", 11, "Stacks, Queues & Linked Lists on HackerRank"),
        (2, "Verilog HDL Simulation Submission", "assignment", 14, "4-bit Adder-Subtractor & Flip-Flops in Multisim/Modelsim"),
        (3, "OS C Programming Assignment (CPU Scheduling)", "assignment", 16, "Implement FCFS, SJF, RR & Priority in C"),
        (0, "Semester End Examination (SEE) – 1BMATCS301", "exam", 28, "Full 5 Modules, 100 marks scaled to 50"),
    ]
    for subj_idx, title, dtype, offset, desc in deadline_specs:
        db.add(
            Deadline(
                user_id=user.id,
                subject_id=subjects[subj_idx].id,
                title=title,
                deadline_type=dtype,
                due_date=today + timedelta(days=offset),
                description=desc,
            )
        )

    # Planner tasks (some today, one unfinished from yesterday to test Reschedule)
    planner_specs = [
        (0, "Revise Wilson's Theorem & Fermat's Little Theorem", "revision", 0, "high", 50, False),
        (1, "Practice Dynamic Method Dispatch & Abstract Classes", "study", 0, "high", 60, False),
        (4, "Implement Infix to Postfix Conversion in C", "study", 0, "medium", 45, True),
        (2, "Complete 4-Variable K-Map POS Problems", "study", -1, "high", 45, False),
    ]
    for subj_idx, title, ttype, day_offset, prio, mins, done in planner_specs:
        mod, top = first_topic(subj_idx, 0)
        db.add(
            PlannerTask(
                user_id=user.id,
                subject_id=subjects[subj_idx].id,
                topic_id=top.id if top else None,
                title=title,
                task_type=ttype,
                scheduled_date=today + timedelta(days=day_offset),
                due_date=today + timedelta(days=6),
                priority=prio,
                estimated_minutes=mins,
                is_completed=done,
            )
        )

    db.commit()
