-- ============================================================
-- database/phase4_schema.sql
-- Phase 4 — Placement Assessment Tables + Seed Questions
--
-- Apply with:
--   mysql -u root -h 127.0.0.1 -P 3307 placement_db < database/phase4_schema.sql
-- ============================================================

USE placement_db;

-- ============================================================
-- questions: system-defined question bank (read-only for students)
-- ============================================================
CREATE TABLE IF NOT EXISTS questions (
    id            INT           NOT NULL AUTO_INCREMENT,
    category      VARCHAR(100)  NOT NULL,
    topic         VARCHAR(100)  NOT NULL,
    question_text TEXT          NOT NULL,
    option_a      VARCHAR(500)  NOT NULL,
    option_b      VARCHAR(500)  NOT NULL,
    option_c      VARCHAR(500)  NOT NULL,
    option_d      VARCHAR(500)  NOT NULL,
    correct_answer CHAR(1)      NOT NULL COMMENT 'A, B, C or D',
    explanation   TEXT,
    created_at    DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (id),
    KEY idx_questions_category (category),
    KEY idx_questions_topic (topic)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- ============================================================
-- assessment_attempts: one record per submitted attempt
-- ============================================================
CREATE TABLE IF NOT EXISTS assessment_attempts (
    id               INT            NOT NULL AUTO_INCREMENT,
    user_id          INT            NOT NULL,
    category         VARCHAR(100)   NOT NULL,
    total_questions  INT            NOT NULL DEFAULT 0,
    correct_answers  INT            NOT NULL DEFAULT 0,
    score_percentage DECIMAL(5,2)   NOT NULL DEFAULT 0.00,
    completed_at     DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (id),
    KEY idx_attempts_user (user_id),
    CONSTRAINT fk_attempt_user
        FOREIGN KEY (user_id) REFERENCES users (id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- ============================================================
-- student_responses: one record per question answered in an attempt
-- ============================================================
CREATE TABLE IF NOT EXISTS student_responses (
    id              INT     NOT NULL AUTO_INCREMENT,
    attempt_id      INT     NOT NULL,
    question_id     INT     NOT NULL,
    selected_answer CHAR(1),
    is_correct      TINYINT NOT NULL DEFAULT 0,

    PRIMARY KEY (id),
    KEY idx_responses_attempt (attempt_id),
    CONSTRAINT fk_response_attempt
        FOREIGN KEY (attempt_id) REFERENCES assessment_attempts (id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_response_question
        FOREIGN KEY (question_id) REFERENCES questions (id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- ============================================================
-- SEED: Quantitative Aptitude (8 questions)
-- ============================================================
INSERT IGNORE INTO questions
  (category, topic, question_text, option_a, option_b, option_c, option_d, correct_answer, explanation)
VALUES

('Quantitative Aptitude', 'Percentage',
 'A student scored 450 marks out of 600. What is the percentage of marks obtained?',
 '70%', '72%', '75%', '80%', 'C',
 '450/600 × 100 = 75%.'),

('Quantitative Aptitude', 'Percentage',
 'The price of an item increased from ₹200 to ₹250. What is the percentage increase?',
 '20%', '25%', '30%', '50%', 'B',
 'Increase = 50. Percentage = 50/200 × 100 = 25%.'),

('Quantitative Aptitude', 'Profit and Loss',
 'A shopkeeper buys an article for ₹500 and sells it for ₹600. What is the profit percentage?',
 '10%', '15%', '20%', '25%', 'C',
 'Profit = 100. Profit% = 100/500 × 100 = 20%.'),

('Quantitative Aptitude', 'Profit and Loss',
 'An article is sold at ₹340 at a loss of 15%. Find the cost price.',
 '₹380', '₹390', '₹400', '₹420', 'C',
 'CP = SP / (1 - loss%) = 340 / 0.85 = ₹400.'),

('Quantitative Aptitude', 'Ratio',
 'If A : B = 3 : 5 and B : C = 2 : 3, then A : C is:',
 '2 : 5', '3 : 5', '2 : 5', '6 : 15', 'A',
 'A:B:C = 6:10:15, simplified A:C = 6:15 = 2:5.'),

('Quantitative Aptitude', 'Time and Work',
 'A can complete a job in 10 days and B in 15 days. Working together, how many days will they take?',
 '5 days', '6 days', '8 days', '12 days', 'B',
 'Combined rate = 1/10 + 1/15 = 1/6. Time = 6 days.'),

('Quantitative Aptitude', 'Time, Speed and Distance',
 'A car travels at 60 km/h for 2.5 hours. What distance does it cover?',
 '120 km', '130 km', '150 km', '160 km', 'C',
 'Distance = Speed × Time = 60 × 2.5 = 150 km.'),

('Quantitative Aptitude', 'Time, Speed and Distance',
 'A train 200 m long crosses a pole in 10 seconds. What is its speed in km/h?',
 '60 km/h', '72 km/h', '80 km/h', '90 km/h', 'B',
 'Speed = 200/10 = 20 m/s = 20 × 18/5 = 72 km/h.');


-- ============================================================
-- SEED: Logical Reasoning (8 questions)
-- ============================================================
INSERT IGNORE INTO questions
  (category, topic, question_text, option_a, option_b, option_c, option_d, correct_answer, explanation)
VALUES

('Logical Reasoning', 'Number Series',
 'Find the next number: 2, 6, 12, 20, 30, ?',
 '40', '42', '44', '46', 'B',
 'Differences are 4,6,8,10,12. Next = 30+12 = 42.'),

('Logical Reasoning', 'Number Series',
 'Find the missing term: 1, 4, 9, 16, ?, 36',
 '20', '25', '24', '30', 'B',
 'These are perfect squares: 1²,2²,3²,4²,5²=25,6².'),

('Logical Reasoning', 'Coding-Decoding',
 'If CAT is coded as 3-1-20, then DOG is coded as:',
 '4-15-7', '4-14-7', '3-15-7', '5-15-7', 'A',
 'Each letter is replaced by its position: D=4, O=15, G=7.'),

('Logical Reasoning', 'Coding-Decoding',
 'If MANGO is written as OCPIQ, what is the code for APPLE?',
 'CRRNF', 'CQQNG', 'CRRNG', 'BRRNG', 'C',
 'Each letter is shifted forward by 2 positions in the alphabet.'),

('Logical Reasoning', 'Analogy',
 'BOOK : LIBRARY :: PAINTING : ?',
 'Museum', 'Artist', 'Canvas', 'Gallery', 'D',
 'A book is kept in a library; a painting is displayed in a gallery.'),

('Logical Reasoning', 'Analogy',
 'Doctor : Hospital :: Teacher : ?',
 'Student', 'School', 'Lesson', 'Chalk', 'B',
 'A doctor works in a hospital; a teacher works in a school.'),

('Logical Reasoning', 'Logical Sequence',
 'Arrange in a logical order: 1-Country, 2-State, 3-District, 4-Village, 5-City',
 '1,2,3,5,4', '1,2,3,4,5', '4,3,5,2,1', '1,2,5,3,4', 'A',
 'Hierarchy: Country > State > District > City > Village.'),

('Logical Reasoning', 'Blood Relations',
 'Pointing to a man, a woman says "His mother is the only daughter of my mother." How is the man related to the woman?',
 'Father', 'Son', 'Brother', 'Nephew', 'B',
 'The only daughter of her mother is herself. So the man''s mother is the woman herself — he is her son.');


-- ============================================================
-- SEED: Verbal Ability (8 questions)
-- ============================================================
INSERT IGNORE INTO questions
  (category, topic, question_text, option_a, option_b, option_c, option_d, correct_answer, explanation)
VALUES

('Verbal Ability', 'Grammar',
 'Choose the correct sentence:',
 'She don''t know the answer.', 'She doesn''t knows the answer.',
 'She doesn''t know the answer.', 'She not know the answer.', 'C',
 'With third-person singular subjects, use "doesn''t" and the base form of the verb.'),

('Verbal Ability', 'Grammar',
 'Fill in the blank: "Neither the manager nor the employees _____ happy."',
 'is', 'are', 'was', 'were', 'B',
 'When "neither…nor" joins subjects, the verb agrees with the subject closest to it ("employees" is plural → "are").'),

('Verbal Ability', 'Vocabulary',
 'Choose the word closest in meaning to BENEVOLENT:',
 'Cruel', 'Generous', 'Lazy', 'Angry', 'B',
 'Benevolent means well-meaning and kindly — closest to Generous.'),

('Verbal Ability', 'Vocabulary',
 'Choose the antonym of VERBOSE:',
 'Wordy', 'Concise', 'Talkative', 'Lengthy', 'B',
 'Verbose means using more words than needed; its antonym is Concise.'),

('Verbal Ability', 'Sentence Correction',
 'Identify the error: "The committee have decided to postpone its meeting."',
 'committee have', 'decided to', 'postpone its', 'No error', 'A',
 '"Committee" is a collective noun treated as singular — use "has" not "have".'),

('Verbal Ability', 'Sentence Correction',
 'Choose the correct form: "She is good ___ mathematics."',
 'in', 'at', 'on', 'with', 'B',
 'The correct preposition with "good" for a subject is "at" (good at mathematics).'),

('Verbal Ability', 'Comprehension',
 'Read: "Hard work is the key to success. Many successful people attribute their achievements to relentless effort." What is the main idea?',
 'Success comes easily.', 'Talent alone leads to success.',
 'Hard work is essential for success.', 'Successful people are lucky.', 'C',
 'The passage states hard work is the key and successful people credit relentless effort.'),

('Verbal Ability', 'Vocabulary',
 'Choose the word closest in meaning to PRAGMATIC:',
 'Idealistic', 'Practical', 'Emotional', 'Theoretical', 'B',
 'Pragmatic means dealing with things sensibly and realistically — closest to Practical.');


-- ============================================================
-- SEED: Technical (8 questions)
-- ============================================================
INSERT IGNORE INTO questions
  (category, topic, question_text, option_a, option_b, option_c, option_d, correct_answer, explanation)
VALUES

('Technical', 'Java',
 'Which keyword is used to inherit a class in Java?',
 'implements', 'extends', 'inherits', 'super', 'B',
 'In Java, the "extends" keyword is used for class inheritance.'),

('Technical', 'Java',
 'What is the size of an int data type in Java?',
 '8 bits', '16 bits', '32 bits', '64 bits', 'C',
 'int in Java is always 32 bits (4 bytes), regardless of platform.'),

('Technical', 'OOP',
 'Which OOP concept allows a class to have multiple methods with the same name but different parameters?',
 'Inheritance', 'Encapsulation', 'Polymorphism', 'Abstraction', 'C',
 'Method overloading (compile-time polymorphism) allows same method name with different parameter lists.'),

('Technical', 'OOP',
 'Which of the following best describes Encapsulation?',
 'Hiding implementation details and exposing only the interface.',
 'A class inheriting properties from another class.',
 'A single interface representing multiple types.',
 'Defining multiple methods with the same name.', 'A',
 'Encapsulation bundles data and methods, exposing only what is necessary.'),

('Technical', 'SQL',
 'Which SQL clause is used to filter groups after a GROUP BY?',
 'WHERE', 'FILTER', 'HAVING', 'ORDER BY', 'C',
 'HAVING filters the results of a GROUP BY clause, similar to how WHERE filters rows.'),

('Technical', 'SQL',
 'Which type of JOIN returns all rows from both tables, with NULLs where there is no match?',
 'INNER JOIN', 'LEFT JOIN', 'RIGHT JOIN', 'FULL OUTER JOIN', 'D',
 'FULL OUTER JOIN returns all rows from both tables, filling NULLs where matches do not exist.'),

('Technical', 'Data Structures',
 'What is the time complexity of searching for an element in a Binary Search Tree (average case)?',
 'O(1)', 'O(log n)', 'O(n)', 'O(n²)', 'B',
 'In a balanced BST, each comparison halves the search space — average O(log n).'),

('Technical', 'HTML/CSS',
 'Which CSS property is used to change the text colour of an element?',
 'font-color', 'text-color', 'color', 'foreground-color', 'C',
 'The CSS property "color" sets the foreground (text) colour of an element.');
