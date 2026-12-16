from datetime import date, timedelta
from sqlalchemy.orm import Session

from app.models import Module, Subject, Topic, User

# Complete VTU 2025 Scheme – Semester 3 CSE Syllabus (all 9 courses)
DEFAULT_SEM3_SYLLABUS = [
    {
        "code": "1BMATCS301",
        "name": "Probability, Distributions and Statistics",
        "subject_type": "theory",
        "credits": 4,
        "semester": 3,
        "scheme": "2025",
        "cie_marks": 50,
        "see_marks": 50,
        "color": "#6366f1",
        "modules": [
            {
                "number": 1,
                "title": "Module-1: Modular Arithmetic",
                "module_type": "module",
                "target_hours": 8.0,
                "topics": [
                    ("Introduction of modular arithmetic and its applications in CSE", "easy"),
                    ("Introduction to Congruences and Linear Congruences", "medium"),
                    ("The Remainder theorem and Solving Polynomials", "medium"),
                    ("Linear Diophantine Equation and System of Linear Congruences", "hard"),
                    ("Euler's Theorem, Wilson Theorem and Fermat's little theorem", "hard"),
                    ("Applications of Congruences – RSA cryptographic algorithm", "hard"),
                ],
            },
            {
                "number": 2,
                "title": "Module-2: Statistics",
                "module_type": "module",
                "target_hours": 8.0,
                "topics": [
                    ("Principles of least squares and curve fitting: y = a + bx", "easy"),
                    ("Curve fitting: y = a + bx + cx^2 and y = ax^b", "medium"),
                    ("Correlation and Coefficient of correlation", "medium"),
                    ("Lines of regression and Angle between regression lines", "medium"),
                    ("Rank correlation analysis", "easy"),
                ],
            },
            {
                "number": 3,
                "title": "Module-3: Probability Distributions",
                "module_type": "module",
                "target_hours": 9.0,
                "topics": [
                    ("Review of basic probability theory", "easy"),
                    ("Random variables (discrete and continuous), PMF and PDF", "medium"),
                    ("Mathematical expectation: mean and variance", "medium"),
                    ("Binomial distribution: mean, standard deviation derivations & problems", "medium"),
                    ("Poisson distribution: mean, standard deviation derivations & problems", "medium"),
                    ("Normal distribution and problem solving", "hard"),
                ],
            },
            {
                "number": 4,
                "title": "Module-4: Joint Probability Distribution",
                "module_type": "module",
                "target_hours": 8.0,
                "topics": [
                    ("Joint probability distribution for two discrete random variables", "medium"),
                    ("Expectation, covariance and correlation of two discrete RVs", "medium"),
                    ("Introduction to Stochastic Process, Probability Vectors & Stochastic matrices", "medium"),
                    ("Regular stochastic matrices and Markov chains", "hard"),
                    ("Higher transition probabilities & Stationary distribution of Regular Markov chains", "hard"),
                ],
            },
            {
                "number": 5,
                "title": "Module-5: Statistical Inference",
                "module_type": "module",
                "target_hours": 9.0,
                "topics": [
                    ("Sampling distribution, standard error and levels of significance", "medium"),
                    ("Testing of hypothesis, confidence limits & simple sampling of attributes", "medium"),
                    ("Sampling variables, Central Limit Theorem & confidence limits for unknown mean", "hard"),
                    ("Test of significance & comparison for large samples (mean, proportion)", "medium"),
                    ("Test of significance for means of two small samples (Student's t-distribution)", "hard"),
                    ("Chi-square distribution as a test of goodness of fit", "hard"),
                ],
            },
            {
                "number": 6,
                "title": "Tutorial Component of PCC (14 Practice Sets)",
                "module_type": "tutorial",
                "target_hours": 28.0,
                "topics": [
                    ("Tutorial 1: Practice problems on linear congruences", "medium"),
                    ("Tutorial 2: Practice problems on Linear Diophantine Equation & System of Linear Congruences", "hard"),
                    ("Tutorial 3: Practice problems on Euler's, Wilson's and Fermat's little theorem", "hard"),
                    ("Tutorial 4: Practice problems on fitting linear form and quadratic form", "medium"),
                    ("Tutorial 5: Practice problems on y = ax^b and correlation", "medium"),
                    ("Tutorial 6: Practice problems on lines of regression and rank correlation", "medium"),
                    ("Tutorial 7: Practice problems on mathematical expectations", "medium"),
                    ("Tutorial 8: Practice problems on Binomial and Poisson distributions", "medium"),
                    ("Tutorial 9: Practice problems on Normal distributions", "hard"),
                    ("Tutorial 10: Practice problems on covariance and correlation of two discrete RVs", "medium"),
                    ("Tutorial 11: Practice problems on Markov chain, stochastic matrices & probability vectors", "hard"),
                    ("Tutorial 12: Practice problems on higher transition probabilities & stationary distributions", "hard"),
                    ("Tutorial 13: Practice problems on test of significance for large samples", "medium"),
                    ("Tutorial 14: Practice problems on test of significance for small samples", "hard"),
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
        "cie_marks": 50,
        "see_marks": 50,
        "color": "#8b5cf6",
        "modules": [
            {
                "number": 1,
                "title": "Module-1: Java Overview, Data Types, Operators & Control Statements",
                "module_type": "module",
                "target_hours": 9.0,
                "topics": [
                    ("An Overview of Java: OOP Paradigms, Abstraction, Three OOP Principles & Lexical Issues", "easy"),
                    ("Data Types, Variables, Type Conversion/Casting, Type Promotion & Arrays", "easy"),
                    ("Operators: Arithmetic, Relational, Boolean Logical, Assignment, Ternary ? & Precedence", "easy"),
                    ("Selection Statements (if, Traditional switch) and Jump Statements (break, continue, return)", "easy"),
                    ("Iteration Statements (while, do-while, for, for-each, var in for loop, Nested Loops)", "medium"),
                ],
            },
            {
                "number": 2,
                "title": "Module-2: Introducing Classes, Methods & Nested Classes",
                "module_type": "module",
                "target_hours": 8.0,
                "topics": [
                    ("Class Fundamentals, Declaring Objects and Object Reference Variables", "easy"),
                    ("Methods, Constructors, 'this' Keyword and Garbage Collection", "medium"),
                    ("Overloading Methods, Objects as Parameters, Argument Passing & Returning Objects", "medium"),
                    ("Recursion, Access Control, static and final keywords", "medium"),
                    ("Introducing Nested and Inner Classes", "hard"),
                ],
            },
            {
                "number": 3,
                "title": "Module-3: Inheritance, Packages & Interfaces",
                "module_type": "module",
                "target_hours": 9.0,
                "topics": [
                    ("Inheritance Basics, super keyword, Multilevel Hierarchy & Constructor Execution", "medium"),
                    ("Method Overriding, Dynamic Method Dispatch & Abstract Classes", "medium"),
                    ("Using final with Inheritance, var with Inheritance & The Object Class", "medium"),
                    ("Packages, Member Access and Importing Packages", "easy"),
                    ("Interfaces: Default Interface Methods, static and private Interface Methods", "hard"),
                ],
            },
            {
                "number": 4,
                "title": "Module-4: Exceptions & Multithreaded Programming",
                "module_type": "module",
                "target_hours": 8.0,
                "topics": [
                    ("Exception-Handling Fundamentals, Exception Types and Uncaught Exceptions", "medium"),
                    ("try, catch, Multiple catch Clauses, Nested try, throw, throws and finally", "medium"),
                    ("Built-in Exceptions, Custom Exception Subclasses & Chained Exceptions", "hard"),
                    ("The Java Thread Model, Main Thread, Creating Single and Multiple Threads", "hard"),
                    ("Using isAlive() and join(), Thread Priorities & Obtaining Thread State", "hard"),
                ],
            },
            {
                "number": 5,
                "title": "Module-5: Enumerations, Type Wrappers, Autoboxing & Generics",
                "module_type": "module",
                "target_hours": 8.0,
                "topics": [
                    ("Enumerations: Fundamentals, values() and valueOf() Methods", "easy"),
                    ("Type Wrappers: Character, Boolean and Numeric Type Wrappers", "easy"),
                    ("Autoboxing and Unboxing in Methods, Expressions, Boolean & Character Values", "medium"),
                    ("Generics: Simple Generics Example & Generic Class with Two Type Parameters", "hard"),
                    ("The General Form of a Generic Class", "medium"),
                ],
            },
            {
                "number": 6,
                "title": "Practical Component of IPCC (Java Lab Programs)",
                "module_type": "practical",
                "target_hours": 28.0,
                "topics": [
                    ("Exp 1: Java program to add TWO matrices of suitable order N", "easy"),
                    ("Exp 2: Stack class holding max 10 integers with Java main method", "medium"),
                    ("Exp 3: Student class (USN, Name, Branch, Phone) for N Student objects", "easy"),
                    ("Exp 4: Shape class with circle, triangle, square subclasses (polymorphism)", "medium"),
                    ("Exp 5: Resizable interface (resizeWidth, resizeHeight) implemented by Rectangle", "medium"),
                    ("Exp 6: Create package mypack, import & implement in a suitable class", "medium"),
                    ("Exp 7: Custom exception DivisionByZero using try, catch, throw and finally", "medium"),
                    ("Exp 8: MyThread class extending Thread with super constructor & concurrent execution", "hard"),
                    ("Exp 9: Enumeration Department (CSE, ISE, ECE, MECH) with valueOf()", "easy"),
                    ("Exp 10: Marks as strings -> wrapper objects -> total & average via autoboxing", "medium"),
                    ("Exp 11: Micro Project (Team project with brief report on Java concepts)", "hard"),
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
        "cie_marks": 50,
        "see_marks": 50,
        "color": "#0ea5e9",
        "modules": [
            {
                "number": 1,
                "title": "Module-1: Boolean Algebra & Gate-Level Minimization",
                "module_type": "module",
                "target_hours": 12.0,
                "topics": [
                    ("Basic Theorems and Properties of Boolean Algebra & Boolean Functions", "easy"),
                    ("Digital Logic Gates and Integrated Circuits", "easy"),
                    ("Gate-Level Minimization: The Map Method & Four-Variable K-Map", "medium"),
                    ("Product of Sums (POS) Simplification & Don't-Care Conditions", "medium"),
                    ("NAND and NOR Implementation", "medium"),
                ],
            },
            {
                "number": 2,
                "title": "Module-2: Combinational & Synchronous Sequential Logic",
                "module_type": "module",
                "target_hours": 12.0,
                "topics": [
                    ("Combinational Circuits: Introduction, Analysis & Design Procedure", "medium"),
                    ("Binary Adder – Subtractor circuits", "medium"),
                    ("Decoders, Encoders and Multiplexers", "medium"),
                    ("Synchronous Sequential Logic: Sequential Circuits & Storage Elements (Latches)", "hard"),
                    ("Flip-Flops and sequential circuit behavior", "hard"),
                ],
            },
            {
                "number": 3,
                "title": "Module-3: Basic Structure of Computers & Machine Instructions",
                "module_type": "module",
                "target_hours": 10.0,
                "topics": [
                    ("Functional Units, Basic Operational Concepts & Bus Structure", "easy"),
                    ("Performance: Processor Clock, Basic Performance Equation, Clock Rate & Measurement", "medium"),
                    ("Instruction Set Architectures: CISC and RISC", "medium"),
                    ("Memory Location and Addresses, Memory Operations", "medium"),
                    ("Instruction and Instruction Sequencing, Addressing Modes", "hard"),
                ],
            },
            {
                "number": 4,
                "title": "Module-4: I/O Organization & The Memory System",
                "module_type": "module",
                "target_hours": 12.0,
                "topics": [
                    ("Accessing I/O Devices & Interrupts (Hardware, Enabling/Disabling, Multiple Devices)", "hard"),
                    ("Direct Memory Access (DMA) and Buses", "hard"),
                    ("The Memory System: Basic Concepts, Semiconductor RAM & Read Only Memory", "medium"),
                    ("Speed, Size and Cost of Memory Systems", "easy"),
                    ("Cache Memories and Mapping Functions", "hard"),
                ],
            },
            {
                "number": 5,
                "title": "Module-5: Basic Processing Unit & Pipelining",
                "module_type": "module",
                "target_hours": 10.0,
                "topics": [
                    ("Basic Processing Unit: Fundamental Concepts & Execution of a Complete Instruction", "hard"),
                    ("Multiple Bus Organization and Hardwired Control", "hard"),
                    ("Pipelining: Basic Concepts and Role of Cache Memory", "medium"),
                    ("Pipeline Performance analysis", "hard"),
                ],
            },
            {
                "number": 6,
                "title": "CCA Activity: Verilog HDL & System Organization Problems",
                "module_type": "practical",
                "target_hours": 30.0,
                "topics": [
                    ("Problem 1: Simplify 4-variable Boolean expression & simulate using logic gates", "medium"),
                    ("Problem 2: Design and simulate 4-bit adder-Subtractor circuit using logic gates", "medium"),
                    ("Problem 3: Verilog HDL for Half/Full Adder & Half/Full Subtractor", "medium"),
                    ("Problem 4: Verilog program to implement types of De-Multiplexer", "medium"),
                    ("Problem 5: Verilog program for SR, JK and D Flip-Flops", "hard"),
                    ("Problem 6: Simulate and verify Verilog programs for SR and JK Flip-Flops", "hard"),
                    ("Problem 7: Document desktop processor, clock speed, cache, RAM, storage & OS details", "easy"),
                    ("Problem 8: Observe CPU, memory, disk & processes via Task Manager / System Monitor", "easy"),
                    ("Problem 9: Measure file transfer rates & access times vs memory hierarchy", "medium"),
                    ("Problem 10: Compare CISC vs RISC architectures across modern processors", "medium"),
                    ("Problem 11: Study semiconductor RAM/ROM capacity, address/data lines & locations", "medium"),
                    ("Problem 12: Hands-on hardware inspection, safe disassembly & reassembly", "medium"),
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
        "cie_marks": 50,
        "see_marks": 50,
        "color": "#10b981",
        "modules": [
            {
                "number": 1,
                "title": "Module-1: Introduction to Operating Systems & System Structures",
                "module_type": "module",
                "target_hours": 9.0,
                "topics": [
                    ("What Operating Systems Do, Computer System Organization & Architecture", "easy"),
                    ("OS Structure, Operations, Process, Memory & Storage Management", "easy"),
                    ("Operating System Services & User–OS Interface", "easy"),
                    ("System Calls, Types of System Calls & System Programs", "medium"),
                    ("Operating System Design, Implementation & Structure", "medium"),
                ],
            },
            {
                "number": 2,
                "title": "Module-2: Process Management, Threads & CPU Scheduling",
                "module_type": "module",
                "target_hours": 8.0,
                "topics": [
                    ("Process Concept, Process Scheduling, Operations on Processes & IPC", "medium"),
                    ("Multi-threaded Programming: Models, Thread Libraries & Threading Issues", "medium"),
                    ("CPU Scheduling: Basic Concepts and Scheduling Criteria", "easy"),
                    ("Scheduling Algorithms (FCFS, SJF, Priority, Round Robin)", "hard"),
                    ("Thread Scheduling and Multiple-Processor Scheduling", "medium"),
                ],
            },
            {
                "number": 3,
                "title": "Module-3: Process Synchronization & Deadlocks",
                "module_type": "module",
                "target_hours": 9.0,
                "topics": [
                    ("Process Synchronization Background & The Critical Section Problem", "medium"),
                    ("Peterson's Solution and Synchronization Hardware", "hard"),
                    ("Semaphores & Classical Problems of Synchronization", "hard"),
                    ("Deadlocks: System Model, Characterization & Handling Methods", "medium"),
                    ("Deadlock Prevention, Avoidance (Banker's), Detection & Recovery", "hard"),
                ],
            },
            {
                "number": 4,
                "title": "Module-4: Memory Management & Virtual Memory",
                "module_type": "module",
                "target_hours": 8.0,
                "topics": [
                    ("Memory Management Strategies: Background, Swapping & Contiguous Allocation", "medium"),
                    ("Paging, Structure of Page Table and Segmentation", "hard"),
                    ("Virtual Memory: Background, Demand Paging & Copy-on-Write", "hard"),
                    ("Page Replacement Algorithms (FIFO, Optimal, LRU)", "hard"),
                    ("Allocation of Frames and Thrashing", "medium"),
                ],
            },
            {
                "number": 5,
                "title": "Module-5: File System, Implementation & Mass Storage",
                "module_type": "module",
                "target_hours": 8.0,
                "topics": [
                    ("File Concept, Access Methods, Directory & Disk Structure, Mounting & Sharing", "easy"),
                    ("File System Structure, Implementation & Directory Implementation", "medium"),
                    ("Allocation Methods (Contiguous, Linked, Indexed) & Free Space Management", "medium"),
                    ("Mass Storage Structure, Disk Structure & Disk Attachment", "easy"),
                    ("Disk Scheduling (FCFS, SSTF, SCAN, C-SCAN) & Disk Management", "medium"),
                ],
            },
            {
                "number": 6,
                "title": "CCA Activity: OS Concepts Implementation in C",
                "module_type": "practical",
                "target_hours": 30.0,
                "topics": [
                    ("C Program 1: Process system calls (fork, exec, wait, create/terminate)", "medium"),
                    ("C Program 2: CPU scheduling algorithms (FCFS, SJF, Round Robin, Priority)", "hard"),
                    ("C Program 3: Producer-Consumer problem using semaphores", "hard"),
                    ("C Program 4: IPC between reader & writer using mkfifo, open, read, write, close", "medium"),
                    ("C Program 5: Banker's Algorithm for Deadlock Avoidance", "hard"),
                    ("C Program 6: Contiguous memory allocation (Worst fit, Best fit, First fit)", "medium"),
                    ("C Program 7: Page replacement algorithms (FIFO, LRU)", "medium"),
                    ("C Program 8: File organization techniques (Single level & Two level directory)", "easy"),
                    ("C Program 9: Linked file allocation strategies simulation", "medium"),
                    ("C Program 10: SCAN disk scheduling algorithm simulation", "medium"),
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
        "cie_marks": 50,
        "see_marks": 50,
        "color": "#f59e0b",
        "modules": [
            {
                "number": 1,
                "title": "Module-1: Introduction, Arrays, Structures & Sparse Matrices",
                "module_type": "module",
                "target_hours": 8.0,
                "topics": [
                    ("Data Structures and Classifications (Primitive & Non-Primitive)", "easy"),
                    ("Pointers and Dynamic Memory Allocation, Arrays & Dynamically Allocated Arrays", "medium"),
                    ("Structures, Unions and Polynomials", "medium"),
                    ("Sparse Matrices: Representation and Transposing a Matrix", "medium"),
                ],
            },
            {
                "number": 2,
                "title": "Module-2: Stacks & Queues",
                "module_type": "module",
                "target_hours": 8.0,
                "topics": [
                    ("Stacks: Definition, Stack Operations, Array & Dynamic Array Representation", "easy"),
                    ("Stack Applications: Polish Notation & Infix to Postfix Conversion", "hard"),
                    ("Evaluation of Postfix Expression", "medium"),
                    ("Queues: Definition, Array Representation and Queue Operations", "easy"),
                ],
            },
            {
                "number": 3,
                "title": "Module-3: Circular Queues & Linked Lists",
                "module_type": "module",
                "target_hours": 9.0,
                "topics": [
                    ("Circular Queues, Circular Queues using Dynamic Arrays & Multiple Stacks/Queues", "medium"),
                    ("Singly Linked Lists and Chains, Representing Chains in C", "medium"),
                    ("Linked Stacks and Queues, Additional List Operations", "medium"),
                    ("Sparse Matrix Representation with Linked Lists & Doubly Linked List", "hard"),
                ],
            },
            {
                "number": 4,
                "title": "Module-4: Trees & Binary Search Trees",
                "module_type": "module",
                "target_hours": 9.0,
                "topics": [
                    ("Trees Terminology, Binary Trees & Properties", "easy"),
                    ("Array and Linked Representation of Binary Trees", "medium"),
                    ("Binary Tree Traversals (Preorder, Inorder, Postorder) & Threaded Binary Trees", "hard"),
                    ("Binary Search Trees: Definition, Searching, Insertion, Deletion & Counting", "hard"),
                ],
            },
            {
                "number": 5,
                "title": "Module-5: Graphs, Hashing & Priority Queues",
                "module_type": "module",
                "target_hours": 8.0,
                "topics": [
                    ("Graphs: Graph Abstract Data Types and Elementary Graph Operations", "medium"),
                    ("Hashing: Introduction, Static Hashing and Dynamic Hashing", "hard"),
                    ("Priority Queues: Single and Double-Ended Priority Queues", "medium"),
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
        "cie_marks": 50,
        "see_marks": 50,
        "color": "#ef4444",
        "modules": [
            {
                "number": 1,
                "title": "Part A: Fixed Set of Experiments",
                "module_type": "practical",
                "target_hours": 14.0,
                "topics": [
                    ("Part A1: Book Structure & Dynamic Library Menu Program (create, display, search, issue, return)", "medium"),
                    ("Part A2: Sparse Matrix Addition and Transpose in C", "medium"),
                    ("Part A3: Menu-Driven Stack of Integers (Push, Pop, Overflow/Underflow, Status)", "easy"),
                    ("Part A4: Printer Queue Simulation using Queue (Add, Process, Count, Overflow/Underflow)", "medium"),
                    ("Part A5: Polynomial Addition using Singly Circular Linked List (SCLL) with Header Nodes", "hard"),
                    ("Part A6: Binary Tree Creation (Level Order) & Preorder/Inorder/Postorder Traversals", "hard"),
                ],
            },
            {
                "number": 2,
                "title": "Part B: Open-Ended Experiments",
                "module_type": "practical",
                "target_hours": 14.0,
                "topics": [
                    ("Part B1: Infix to Postfix Converter with Bracket Nesting & Syntax Validation", "hard"),
                    ("Part B2: University Student Records Manager using Linked Lists (SLL/DLL/CLL)", "medium"),
                    ("Part B3: Manufacturing Parts Repository (Part/Model No. add, remove, fast search)", "medium"),
                    ("Part B4: Hierarchical Numeric Key Data Manager (Insert, Traverse, Key Search)", "hard"),
                    ("Part B5: Employee Records Storage & Search using Suitable Indexing Mechanism", "hard"),
                    ("Part B6: City Road Connectivity Graph Analysis (Create, Display, Reachable Cities, Path Check)", "hard"),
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
        "cie_marks": 50,
        "see_marks": 50,
        "color": "#ec4899",
        "modules": [
            {
                "number": 1,
                "title": "Set of Experiments: Git Version Control & Collaboration",
                "module_type": "practical",
                "target_hours": 28.0,
                "topics": [
                    ("Exp 1: Setting Up & Basic Commands (git init, add, commit)", "easy"),
                    ("Exp 2: Branching & Merging (create feature-branch, switch to master, merge)", "easy"),
                    ("Exp 3: Stashing Changes (stash, switch branches, apply stashed changes)", "medium"),
                    ("Exp 4: Collaboration & Remote Repositories (clone remote Git repository)", "easy"),
                    ("Exp 5: Fetch & Rebase local branch onto updated remote branch", "medium"),
                    ("Exp 6: Merge feature-branch into master with custom commit message", "easy"),
                    ("Exp 7: Git Tags and Releases (create lightweight tag v1.0)", "easy"),
                    ("Exp 8: Advanced Git Operations (cherry-pick commit range from source-branch)", "hard"),
                    ("Exp 9: Analysing Git History (view commit author, date & message by ID)", "easy"),
                    ("Exp 10: Filter commits by author and date range", "medium"),
                    ("Exp 11: Display the last five commits in repository history", "easy"),
                    ("Exp 12: Undo changes introduced by a specific commit ID (git revert)", "medium"),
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
        "cie_marks": 50,
        "see_marks": 50,
        "color": "#14b8a6",
        "modules": [
            {
                "number": 1,
                "title": "Set of Experiments: Python, NumPy, Pandas & Visualization",
                "module_type": "practical",
                "target_hours": 28.0,
                "topics": [
                    ("Exp 1: Load & explore real-world CSV dataset using Pandas in Jupyter Notebook", "easy"),
                    ("Exp 2: Extract numerical attributes & compute statistical measures with NumPy/Pandas", "easy"),
                    ("Exp 3: Dataset quality analysis (missing values count, percentage & quality report)", "medium"),
                    ("Exp 4: Data cleaning (imputation with mean/median/mode & before/after comparison)", "medium"),
                    ("Exp 5: Detect and remove duplicate records using Pandas", "easy"),
                    ("Exp 6: Data filtering, sorting and query selection for business questions", "medium"),
                    ("Exp 7: Grouping and aggregation summaries (counts, averages, totals)", "medium"),
                    ("Exp 8: Exploratory statistical analysis for patterns, variations & anomalies", "medium"),
                    ("Exp 9: Bar charts and pie charts for categorical data (Matplotlib/Seaborn)", "easy"),
                    ("Exp 10: Line plots and scatter plots for trends & variable relationships", "medium"),
                    ("Exp 11: Correlation analysis (correlation matrix & heatmap visualization)", "hard"),
                    ("Exp 12: End-to-end Exploratory Data Analysis (EDA) micro-project in Jupyter", "hard"),
                ],
            },
        ],
    },
    {
        "code": "1BCP308",
        "name": "Community Project / Societal Project (PBL)",
        "subject_type": "project",
        "credits": 1,
        "semester": 3,
        "scheme": "2025",
        "cie_marks": 50,
        "see_marks": 50,
        "color": "#64748b",
        "modules": [
            {
                "number": 1,
                "title": "Phase 1: Problem Identification & Feasibility (Weeks 1–5)",
                "module_type": "project",
                "target_hours": 10.0,
                "topics": [
                    ("Week 1: Course introduction, ethics, conduct & team formation", "easy"),
                    ("Week 2: Community problem identification & topic selection (from 79+ SDG areas)", "easy"),
                    ("Week 3: Stakeholder interaction and preliminary field survey", "medium"),
                    ("Week 4: Problem statement, scope and objective formulation", "medium"),
                    ("Week 5: Literature / case study review & baseline analysis", "medium"),
                ],
            },
            {
                "number": 2,
                "title": "Phase 2: Design, Development & Testing (Weeks 6–11)",
                "module_type": "project",
                "target_hours": 12.0,
                "topics": [
                    ("Week 6: Project planning, Gantt chart & team role assignment", "easy"),
                    ("Week 7: Feasibility analysis and engineering solution brainstorming", "medium"),
                    ("Week 8: Selection of final solution, concept note & design approach", "medium"),
                    ("Week 9: Data processing, calculations, sizing & technical analysis", "medium"),
                    ("Week 10: Prototype / model / software app development", "hard"),
                    ("Week 11: Testing, refinement and user validation", "hard"),
                ],
            },
            {
                "number": 3,
                "title": "Phase 3: Field Implementation, Report & Viva (Weeks 12–15)",
                "module_type": "project",
                "target_hours": 8.0,
                "topics": [
                    ("Week 12: Field implementation, community demonstration & evidence record", "hard"),
                    ("Week 13: Documentation of outcomes, stakeholder feedback & impact draft report", "medium"),
                    ("Week 14: Presentation deck preparation and mock viva practice", "easy"),
                    ("Week 15: Final presentation, report submission, viva & reflection", "medium"),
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
            cie_marks=int(s_data.get("cie_marks", 50)),
            see_marks=int(s_data.get("see_marks", 50)),
            color=s_data.get("color", "#6366f1"),
            exam_date=exam_dt,
            revision_status="not_started",
            personal_notes="",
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

                topic = Topic(
                    module_id=mod.id,
                    subject_id=subj.id,
                    title=t_title,
                    difficulty=t_diff,
                    status="not_started",
                    is_completed=False,
                    estimated_hours=est_hrs,
                    revision_status="none",
                    order_index=t_idx + 1,
                    completed_at=None,
                )
                db.add(topic)

        created_subjects.append(subj)
    db.flush()
    return created_subjects


def ensure_default_syllabus_for_user(db: Session, user_id: int, commit: bool = True) -> int:
    """Idempotently add any missing Sem 3 default syllabus courses to a user's dashboard."""
    existing_codes = {
        (row[0] or "").strip().upper()
        for row in db.query(Subject.code).filter(Subject.user_id == user_id).all()
    }
    missing = [
        subj for subj in DEFAULT_SEM3_SYLLABUS if subj["code"].strip().upper() not in existing_codes
    ]
    if not missing:
        return 0

    import_syllabus_payload(db, user_id, missing)
    if commit:
        db.commit()
    return len(missing)


def sync_default_syllabus_for_all_users() -> dict:
    """Ensure every registered user in the database has the Semester 3 syllabus subjects and topics."""
    from app.database import SessionLocal

    db = SessionLocal()
    try:
        users = db.query(User).all()
        users_updated = 0
        subjects_added = 0
        for u in users:
            added = ensure_default_syllabus_for_user(db, u.id, commit=False)
            if added:
                users_updated += 1
                subjects_added += added
        if subjects_added:
            db.commit()
        return {"users_checked": len(users), "users_updated": users_updated, "subjects_added": subjects_added}
    finally:
        db.close()
