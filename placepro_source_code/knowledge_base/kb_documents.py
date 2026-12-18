"""
knowledge_base/kb_documents.py
--------------------------------
Phase 6 — Curated placement-preparation knowledge base.

This file defines the SYSTEM KNOWLEDGE BASE used by the RAG chatbot.
All content is original educational material written for this project.
No external web scraping is used. No invented citations.

Each entry is a dict:
  title   : str  — document title (must be unique)
  topic   : str  — broad topic label
  source  : str  — always 'PlacePro Knowledge Base'
  content : str  — full document text, chunked later by rag_service

CHUNKING NOTE:
  Content is split at blank lines (paragraph boundaries) by the
  chunking service. Write content with clear paragraph breaks.
"""

KNOWLEDGE_DOCUMENTS = [

    # ------------------------------------------------------------------
    # 1. Java Fundamentals
    # ------------------------------------------------------------------
    {
        "title":  "Java Fundamentals",
        "topic":  "Java",
        "source": "PlacePro Knowledge Base",
        "content": """\
Java is a high-level, object-oriented, platform-independent programming language. It follows the principle "Write Once, Run Anywhere" because compiled Java bytecode runs on any device with a Java Virtual Machine (JVM).

Core Java concepts for placement preparation:
Data types: Java has primitive types (int, float, double, char, boolean, byte, short, long) and reference types (objects, arrays, strings).
Variables and operators: Arithmetic, relational, logical, assignment and bitwise operators are frequently tested.
Control flow: if-else, switch, for, while, do-while and enhanced for loops.
Arrays: One-dimensional and two-dimensional arrays. Array traversal, sorting and searching are common interview topics.
Strings: The String class is immutable. Use StringBuilder for mutable string operations. Common methods: length(), charAt(), substring(), equals(), indexOf(), toUpperCase(), split().

Exception handling in Java:
Java uses try-catch-finally blocks. Checked exceptions must be declared or caught. Unchecked exceptions (RuntimeException) do not need to be declared.
Common exceptions: NullPointerException, ArrayIndexOutOfBoundsException, ClassCastException, NumberFormatException.
Custom exceptions can be created by extending Exception or RuntimeException.

Collections framework:
ArrayList: Resizable array. Use when you need fast random access.
LinkedList: Doubly linked list. Use when you need frequent insertions/deletions.
HashMap: Key-value pairs with O(1) average access.
HashSet: Unique elements, no ordering.
TreeMap/TreeSet: Sorted key/element order.
Stack and Queue: Use ArrayDeque for both stack and queue behaviour.

Java interview tips:
Understand the difference between == and .equals() for String comparison.
Know how to write simple programs: factorial, Fibonacci, palindrome, prime check.
Understand static, final and abstract keywords.
Be prepared to explain the main() method signature.
""",
    },

    # ------------------------------------------------------------------
    # 2. OOP Concepts
    # ------------------------------------------------------------------
    {
        "title":  "OOP Interview Preparation",
        "topic":  "OOP",
        "source": "PlacePro Knowledge Base",
        "content": """\
Object-Oriented Programming (OOP) is a programming paradigm based on the concept of objects. Java, C++ and Python are popular OOP languages used in placement interviews.

The four pillars of OOP:

Encapsulation: Wrapping data (fields) and methods together inside a class. Access to data is controlled using access modifiers (private, protected, public). Getters and setters provide controlled access.

Inheritance: A child class inherits properties and behaviour from a parent class using the extends keyword in Java. It promotes code reuse. Types: single, multilevel and hierarchical inheritance. Java does not support multiple inheritance of classes (but supports it through interfaces).

Polymorphism: The ability of an object to take many forms.
Compile-time polymorphism (method overloading): Same method name, different parameter lists.
Runtime polymorphism (method overriding): A child class provides a specific implementation of a method defined in the parent class.

Abstraction: Hiding implementation details and showing only essential features. Achieved through abstract classes and interfaces. An abstract class can have both abstract methods (no body) and concrete methods.

Important OOP terms:
Class: A blueprint for creating objects.
Object: An instance of a class.
Constructor: A special method called when an object is created. Same name as the class.
this keyword: Refers to the current object.
super keyword: Refers to the parent class.
Interface: A contract that a class must implement. Supports multiple inheritance. All methods are public and abstract by default (before Java 8).

Common OOP interview questions:
What is the difference between an abstract class and an interface?
Explain the difference between method overloading and overriding.
What is a constructor? Can a constructor be private?
What is the difference between IS-A and HAS-A relationships?
What is a static method? Can you override a static method?
""",
    },

    # ------------------------------------------------------------------
    # 3. Data Structures
    # ------------------------------------------------------------------
    {
        "title":  "Data Structures Preparation",
        "topic":  "Data Structures",
        "source": "PlacePro Knowledge Base",
        "content": """\
Data Structures is one of the most important topics for placement and technical interviews. Understanding how data is stored and accessed efficiently is fundamental to software development.

Arrays:
A contiguous block of memory storing elements of the same type.
Access: O(1). Insertion/deletion: O(n).
Common problems: reverse an array, find duplicates, two-sum problem, sliding window, prefix sum.

Linked Lists:
A sequence of nodes where each node contains data and a pointer to the next node.
Types: singly linked list, doubly linked list, circular linked list.
Access: O(n). Insertion/deletion at head: O(1).
Common problems: reverse a linked list, detect a cycle (Floyd's algorithm), find the middle node, merge two sorted lists.

Stacks:
Last-In First-Out (LIFO) data structure.
Operations: push, pop, peek — all O(1).
Applications: function call stack, balanced parentheses checking, undo operations, expression evaluation.

Queues:
First-In First-Out (FIFO) data structure.
Operations: enqueue, dequeue — all O(1) with a proper implementation.
Variants: circular queue, priority queue, deque.
Applications: breadth-first search, task scheduling, print queues.

Trees:
A hierarchical data structure with a root node and children.
Binary Tree: each node has at most 2 children.
Binary Search Tree (BST): left child < parent < right child. Search: O(log n) average.
Tree traversals: inorder (left-root-right), preorder (root-left-right), postorder (left-right-root).
Common operations: height of tree, count nodes, check if balanced, lowest common ancestor.

Graphs:
A collection of nodes (vertices) connected by edges.
Representations: adjacency matrix (O(V²) space), adjacency list (O(V+E) space).
Traversals: Breadth-First Search (BFS) using a queue, Depth-First Search (DFS) using a stack or recursion.
Applications: shortest path, cycle detection, topological sort.

Sorting algorithms (know time complexities):
Bubble Sort: O(n²). Simple but slow.
Selection Sort: O(n²).
Insertion Sort: O(n²). Good for nearly sorted data.
Merge Sort: O(n log n). Stable sort. Uses divide and conquer.
Quick Sort: O(n log n) average. Fastest in practice but O(n²) worst case.

Searching:
Linear Search: O(n).
Binary Search: O(log n). Requires sorted array.

Important for interviews:
Practice writing code for linked list reversal, stack using array, queue using two stacks, binary search and tree traversal.
""",
    },

    # ------------------------------------------------------------------
    # 4. SQL Basics
    # ------------------------------------------------------------------
    {
        "title":  "SQL Interview Preparation",
        "topic":  "SQL",
        "source": "PlacePro Knowledge Base",
        "content": """\
SQL (Structured Query Language) is used to manage and query relational databases. SQL queries are tested in almost every placement technical round.

Basic SQL commands:
SELECT: Retrieve data from a table. SELECT * FROM students;
WHERE: Filter rows. SELECT name FROM students WHERE marks > 70;
ORDER BY: Sort results. SELECT * FROM students ORDER BY marks DESC;
LIMIT: Restrict number of rows. SELECT * FROM students LIMIT 5;

Filtering and conditions:
AND, OR, NOT: Combine conditions.
IN: Check if a value matches any in a list. WHERE department IN ('CSE', 'IT');
BETWEEN: Range check. WHERE marks BETWEEN 60 AND 90;
LIKE: Pattern matching. WHERE name LIKE 'A%'; (names starting with A)
IS NULL / IS NOT NULL: Check for null values.

Aggregate functions:
COUNT(*): Count rows.
SUM(column): Total sum.
AVG(column): Average value.
MAX(column) / MIN(column): Highest / lowest value.

GROUP BY and HAVING:
GROUP BY groups rows with the same value. HAVING filters groups (like WHERE but for aggregates).
Example: SELECT department, COUNT(*) FROM students GROUP BY department HAVING COUNT(*) > 10;

Joins (most important for interviews):
INNER JOIN: Returns rows that match in both tables.
LEFT JOIN: All rows from the left table plus matching rows from the right table.
RIGHT JOIN: All rows from the right table plus matching rows from the left table.
FULL OUTER JOIN: All rows from both tables.
Self JOIN: Join a table with itself (e.g., find employees who earn more than their manager).

Subqueries:
A query nested inside another. Example: SELECT name FROM students WHERE marks = (SELECT MAX(marks) FROM students);

DDL vs DML vs DCL:
DDL (Data Definition Language): CREATE, ALTER, DROP — defines structure.
DML (Data Manipulation Language): INSERT, UPDATE, DELETE, SELECT — manipulates data.
DCL (Data Control Language): GRANT, REVOKE — controls access.
TCL (Transaction Control): COMMIT, ROLLBACK, SAVEPOINT.

Common SQL interview questions:
Find the second-highest salary. Find duplicate records. List employees not in a department. Count students per department.
Practice these on SQLZoo or HackerRank SQL track.
""",
    },

    # ------------------------------------------------------------------
    # 5. Aptitude Preparation
    # ------------------------------------------------------------------
    {
        "title":  "Quantitative Aptitude Preparation",
        "topic":  "Aptitude",
        "source": "PlacePro Knowledge Base",
        "content": """\
Quantitative Aptitude is tested in almost every company's placement written test. It covers arithmetic, algebra and data interpretation.

Percentage:
Percentage means per hundred. x% of y = (x/100) × y.
Percentage increase = (Increase/Original) × 100.
Percentage decrease = (Decrease/Original) × 100.
Successive percentage change: If a value changes by a% then b%, net change = a + b + (ab/100).

Profit and Loss:
Profit = Selling Price (SP) − Cost Price (CP).
Loss = Cost Price − Selling Price.
Profit% = (Profit/CP) × 100.
Loss% = (Loss/CP) × 100.
Marked Price (MP): The price before discount. Discount = MP − SP.

Ratio and Proportion:
A ratio a:b means for every a units of one quantity there are b units of another.
If a:b = c:d, then a×d = b×c (cross multiplication).
Proportion problems often involve mixtures, sharing and scaling.

Time and Work:
If A can complete a job in n days, A does 1/n of the work per day.
Combined work rate: If A does 1/a and B does 1/b per day, together they do (1/a + 1/b) per day.
Pipes and cisterns follow the same logic (filling = positive rate, draining = negative rate).

Time, Speed and Distance:
Distance = Speed × Time.
Average Speed = Total Distance / Total Time (not the average of speeds).
Relative speed: Objects moving in the same direction → subtract speeds. Opposite direction → add speeds.
Trains: Time to cross a pole = Train Length / Speed. Time to cross a platform = (Train + Platform Length) / Speed.

Simple and Compound Interest:
Simple Interest (SI) = (P × R × T) / 100.
Compound Interest (CI) = P × (1 + R/100)^T − P.

Tips for aptitude exams:
Memorise tables up to 20, squares up to 30, cubes up to 15.
Practice mental calculation for quick answers.
Use elimination method for MCQs when unsure.
Manage time: skip difficult questions and return to them.
""",
    },

    # ------------------------------------------------------------------
    # 6. Logical Reasoning
    # ------------------------------------------------------------------
    {
        "title":  "Logical Reasoning Preparation",
        "topic":  "Logical Reasoning",
        "source": "PlacePro Knowledge Base",
        "content": """\
Logical Reasoning assesses your ability to identify patterns, analyse information and draw conclusions. It is a key section in placement aptitude tests.

Number Series:
Identify the rule (arithmetic, geometric, Fibonacci, squares, cubes, alternating patterns).
Steps: Check differences between consecutive terms. If differences are constant → arithmetic. If ratios are constant → geometric.

Coding-Decoding:
Letter-shift coding: Each letter is replaced by a letter shifted by a fixed number. Example: A → D means +3 shift.
Position-based coding: Use alphabetical positions (A=1, B=2, ..., Z=26).
Reverse coding: Letters may be coded in reverse (Z=1, Y=2, ...).
Tip: Always check the most obvious pattern first.

Analogy:
Find the relationship in the given pair and apply it to the incomplete pair.
Word analogies: Doctor : Hospital :: Teacher : School (place of work).
Number analogies: 4:16 :: 5:25 (square relationship).
Letter analogies: AC:EG :: BD:FH (alternating letter skip).

Logical Sequence / Series:
Arrange items (words, numbers, events) in a logical order based on size, rank, time or logic.
Blood relation problems: Draw a family tree. Use M (male) and F (female) labels.
Direction problems: Use a compass diagram. Track each movement carefully.

Statement and Conclusion:
Read the given statements as absolute truths.
Choose conclusions that follow logically from the statements alone.
Do not use external knowledge or assumptions.

Seating arrangements:
Linear arrangements: Note positions relative to each other (left, right, next to, between).
Circular arrangements: One person is fixed as reference. Arrange others relative to them.

Data Sufficiency:
Determine whether the given statements are enough to answer the question.
You do not need to solve the problem — only decide if sufficient information is provided.

Practice tips:
Practice 20–30 questions per topic daily.
Review wrong answers to identify weak patterns.
Time yourself: target 60–90 seconds per question in exams.
""",
    },

    # ------------------------------------------------------------------
    # 7. Verbal Ability
    # ------------------------------------------------------------------
    {
        "title":  "Verbal Ability Preparation",
        "topic":  "Verbal Ability",
        "source": "PlacePro Knowledge Base",
        "content": """\
Verbal Ability tests language proficiency including grammar, vocabulary, reading comprehension and sentence construction. It is included in placement tests by most major IT companies.

Grammar essentials:
Subject-verb agreement: A singular subject takes a singular verb. "The team is playing" (not "are").
Tenses: Present simple, past simple, present perfect, past perfect, future tenses. Know when to use each.
Active vs Passive voice: Active — The student wrote the exam. Passive — The exam was written by the student.
Articles: Use "a" before consonant sounds, "an" before vowel sounds. Use "the" for specific or already mentioned nouns.
Prepositions: at (a point in time/place), in (larger area/period), on (a surface/specific day).

Vocabulary:
Synonyms: Words with similar meaning. Example: Brave → Courageous, Valiant.
Antonyms: Words with opposite meaning. Example: Brave → Cowardly.
Word roots help guess meanings: "bene" = good (beneficial, benevolent), "mal" = bad (malicious, malfunction).
Idioms and phrases: Learn common idioms tested in placement exams.

Reading Comprehension:
Read the passage carefully before answering questions.
Identify the main idea in the first or last sentence of each paragraph.
Answer based on what is stated in the passage — not your personal knowledge.
For inference questions, choose the answer most supported by the passage.
Manage time: spend 2–3 minutes reading, then answer questions.

Sentence Correction:
Check subject-verb agreement first.
Then check tense consistency within the sentence.
Eliminate redundant words or awkward phrasing.
Choose the option that is grammatically correct and natural-sounding.

Fill in the blanks:
Read the full sentence to understand context before choosing a word.
If two options seem similar, choose the one that fits both grammatically and contextually.

Error spotting:
Divide the sentence into parts and analyse each part.
Common errors: wrong article, incorrect preposition, subject-verb disagreement, wrong tense.

Practice resources:
Solve 20–30 verbal questions daily.
Read English newspapers (The Hindu, Times of India) for vocabulary exposure.
Use word lists for placement exams (top 500 vocabulary words).
""",
    },

    # ------------------------------------------------------------------
    # 8. Resume Preparation
    # ------------------------------------------------------------------
    {
        "title":  "Resume Preparation Guide",
        "topic":  "Resume",
        "source": "PlacePro Knowledge Base",
        "content": """\
A strong resume is essential for getting shortlisted in campus placements. Your resume should be clear, concise and highlight your most relevant skills and achievements.

Resume structure:
Header: Name (prominent), contact number, professional email, LinkedIn profile URL (if available).
Career Objective: 2–3 lines stating your goal and what you bring to the role. Keep it specific to the job type you are applying for.
Education: List degrees in reverse chronological order. Include CGPA/percentage, institution name and graduation year.
Technical Skills: List programming languages, tools, frameworks and technologies you know. Be honest — only list what you can discuss in an interview.
Projects: Include 2–3 significant projects. For each, write a 1–2 line description, the technologies used and what you built or achieved. Mention team size if relevant.
Certifications: Include relevant online certifications (NPTEL, Coursera, HackerRank, etc.).
Achievements: Academic ranks, hackathon wins, coding contest performance.
Extracurricular / Leadership: Relevant clubs, events organised, volunteer work.

Resume tips:
Keep the resume to 1 page for freshers.
Use a clean, professional font (Arial, Calibri, Times New Roman) in size 10–12.
Use bullet points, not paragraphs.
Use action verbs: Developed, Designed, Implemented, Built, Optimised, Led.
Quantify achievements where possible: "Improved query performance by 40%."
Tailor your resume for different roles by emphasising relevant skills.
Proofread carefully — grammar errors leave a poor impression.
Save and send as a PDF to preserve formatting.
Avoid photos, personal information (age, religion, marital status) unless required.

Common mistakes:
Spelling errors and typos.
Using a casual or unprofessional email address.
Listing skills you cannot discuss in an interview.
Vague project descriptions with no mention of technology or outcome.
Using a dense, unreadable layout.

What interviewers look for:
Consistency between resume content and what the student says in interviews.
Clear and concise descriptions.
Evidence of practical experience through projects.
Genuine technical skills.
""",
    },

    # ------------------------------------------------------------------
    # 9. Interview Preparation
    # ------------------------------------------------------------------
    {
        "title":  "Technical Interview Preparation",
        "topic":  "Interview",
        "source": "PlacePro Knowledge Base",
        "content": """\
Placement interviews typically have two to three rounds: an aptitude/online test, a technical interview and an HR interview.

Technical interview preparation:
Know your resume thoroughly — interviewers will ask about every project and skill listed.
Prepare to code on paper or a whiteboard — practice without an IDE.
Revise core subjects: OOP, Data Structures, Algorithms, DBMS and OS fundamentals.
Practice common coding problems: array manipulation, linked list operations, sorting, searching, recursion and dynamic programming basics.
Understand time and space complexity — be ready to explain the Big O of your solutions.

Common technical interview questions:
Write a program to reverse a string without using built-in functions.
Implement a stack using an array.
Explain the difference between a stack and a queue.
Write a program to check if a number is prime.
Explain what happens when you type a URL in a browser.
What is normalisation in databases?
What is deadlock and how can it be prevented?
Explain the differences between TCP and UDP.

HR interview preparation:
Tell me about yourself: Prepare a 60–90 second structured answer covering your background, education, skills and goals.
Why do you want to join this company? Research the company before the interview.
Where do you see yourself in 5 years? Show ambition aligned with the role.
What are your strengths and weaknesses? Be honest and self-aware.
Describe a challenge you faced and how you overcame it. Use the STAR method (Situation, Task, Action, Result).

Group Discussion (GD):
Listen carefully to others before speaking.
Contribute early but do not dominate.
Support your points with facts or examples.
Acknowledge valid points made by others.
Summarise the discussion if given the opportunity.

Interview day tips:
Dress professionally and arrive 10–15 minutes early.
Bring printed copies of your resume.
Make eye contact and speak clearly.
If you do not know an answer, say so honestly and explain your thought process.
Ask one or two thoughtful questions about the role or team at the end.
""",
    },

    # ------------------------------------------------------------------
    # 10. Java Developer Role Guide
    # ------------------------------------------------------------------
    {
        "title":  "Java Developer Role Preparation",
        "topic":  "Java",
        "source": "PlacePro Knowledge Base",
        "content": """\
If you are targeting a Java Developer role, focus your preparation on the following areas.

Core Java skills required:
Java fundamentals: data types, control flow, arrays, strings.
Object-Oriented Programming: classes, objects, inheritance, polymorphism, encapsulation, abstraction.
Exception handling: try-catch-finally, custom exceptions, checked vs unchecked exceptions.
Collections framework: ArrayList, HashMap, HashSet, LinkedList, TreeMap, Iterator.
Java I/O: File reading and writing, BufferedReader, Scanner.
Multithreading basics: Thread class, Runnable interface, synchronisation concepts.

Data Structures knowledge required:
Arrays, Linked Lists, Stacks, Queues, Trees, Graphs.
Know the time and space complexity of common operations.
Practice coding these from scratch in Java.

Database skills:
SQL queries: SELECT, INSERT, UPDATE, DELETE, JOIN, GROUP BY, WHERE, HAVING.
JDBC basics: connecting a Java application to a MySQL database.
Understanding of database normalisation.

Tools and practices:
Git: version control, branching, commits, pull requests.
IDE: IntelliJ IDEA or Eclipse.
Build tools: Maven or Gradle basics.
Unit testing: JUnit basics.

Preparation plan for Java Developer:
Week 1–2: Revise Core Java and OOP thoroughly.
Week 3–4: Practice Data Structures coding problems in Java.
Week 5–6: Revise SQL and practice join/aggregate queries.
Week 7: Mock interviews, resume review and aptitude practice.
Week 8: Rest, revision and interview preparation.

Common Java Developer interview questions:
What is the difference between ArrayList and LinkedList?
Explain the Java Memory Model.
What is the difference between == and .equals()?
What is a Java interface and when would you use it?
Explain HashMap internal working.
Write a Java program to find duplicate elements in an array.
""",
    },

    # ------------------------------------------------------------------
    # 11. Placement General Guidance
    # ------------------------------------------------------------------
    {
        "title":  "General Placement Preparation Guide",
        "topic":  "Placement",
        "source": "PlacePro Knowledge Base",
        "content": """\
Campus placement preparation requires consistent effort across multiple areas. Here is a structured approach.

Understand the selection process:
Most companies follow: Online Aptitude Test → Technical Interview → HR Interview.
Some add: Group Discussion, Coding Test, Domain-specific test.
Research the company's specific process before applying.

Build a strong technical foundation:
Choose one programming language and master it (Java, Python or C++ are most common).
Revise Data Structures and Algorithms — this is the most critical area.
Revise OOP concepts thoroughly.
Practice SQL — most roles require database knowledge.
Build 2–3 projects to demonstrate practical skills.

Aptitude and Reasoning:
Practice Quantitative Aptitude daily: Percentages, Profit-Loss, Ratio, Time-Work, Speed-Distance.
Practice Logical Reasoning: Series, Coding-Decoding, Analogy, Arrangements.
Practice Verbal Ability: Grammar, Vocabulary, Reading Comprehension.
Time management is as important as accuracy.

Resume and profile:
Create a clean, 1-page resume.
List only genuine skills.
Include 2–3 strong projects with clear descriptions.
Get internship experience if possible.

Soft skills and communication:
Practice speaking about your projects confidently.
Work on English communication — many interviews are conducted in English.
Practice mock interviews with peers or seniors.
Develop a 60-second self-introduction.

Timeline (8-week plan):
Week 1–2: Core programming language revision.
Week 3–4: Data Structures and Algorithms.
Week 5: SQL and DBMS basics.
Week 6: Aptitude and Reasoning.
Week 7: Mock tests, HR interview practice.
Week 8: Final revision and resume polish.

Companies and what they look for:
Service companies (TCS, Infosys, Wipro, Cognizant): Aptitude, communication, attitude, basic technical.
Product companies (startups, mid-size): Data structures, algorithms, coding ability, problem-solving.
Core companies: Domain-specific technical knowledge plus aptitude.
Research and understand the company's focus before interview day.
""",
    },

    # ------------------------------------------------------------------
    # 12. Python Basics
    # ------------------------------------------------------------------
    {
        "title":  "Python for Placement Preparation",
        "topic":  "Python",
        "source": "PlacePro Knowledge Base",
        "content": """\
Python is a versatile, beginner-friendly language widely used in placements, especially for data-focused and backend roles.

Python fundamentals:
Variables and data types: int, float, str, bool, list, tuple, set, dict.
No explicit type declaration — Python uses dynamic typing.
Indentation defines code blocks (no braces like Java).

Control flow:
if-elif-else, for loops, while loops, break, continue, pass.
List comprehensions: [x*2 for x in range(10)] — concise and Pythonic.

Functions:
def keyword. Default arguments, *args (variable positional), **kwargs (keyword arguments).
Lambda functions: small anonymous functions. Example: square = lambda x: x**2.

Data structures in Python:
List: Ordered, mutable, allows duplicates. append(), remove(), sort(), reverse().
Tuple: Ordered, immutable. Used for fixed data.
Set: Unordered, unique elements. add(), discard(), union(), intersection().
Dictionary: Key-value pairs. get(), keys(), values(), items(). Dictionary comprehensions.

String operations:
Strings are immutable. Common methods: split(), join(), strip(), replace(), find(), format().
f-strings (formatted strings): f"Hello, {name}" — preferred in modern Python.

File handling:
open(filename, mode) with modes 'r', 'w', 'a', 'rb'.
Use with statement: with open('file.txt', 'r') as f: data = f.read()

Useful standard library modules:
math: math.sqrt(), math.factorial(), math.ceil().
os: file system operations.
sys: system-specific parameters.
collections: Counter, defaultdict, deque.
itertools: combinations, permutations, product.

Python for data roles:
NumPy: numerical arrays and mathematical operations.
Pandas: data manipulation (DataFrames, groupby, merge).
Matplotlib/Seaborn: data visualisation.

Python interview tips:
Know how to implement basic algorithms in Python.
Understand list vs tuple vs set vs dict — when to use each.
Practice string manipulation and list comprehension problems.
Write clean, Pythonic code rather than translating Java/C logic.
""",
    },

]
