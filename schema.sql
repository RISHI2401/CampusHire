-- schema.sql
DROP TABLE IF EXISTS applications;
DROP TABLE IF EXISTS drives;
DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS companies;
DROP TABLE IF EXISTS users;

-- 1. users table
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('admin', 'company', 'student')),
    status TEXT NOT NULL CHECK (status IN ('active', 'pending', 'blacklisted'))
);

-- 2. companies table
CREATE TABLE companies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    company_name TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
);

-- 3. students table
CREATE TABLE students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    cgpa REAL NOT NULL,
    branch TEXT NOT NULL,
    contact TEXT,
    resume TEXT,
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
);

-- 4. drives table
CREATE TABLE drives (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('pending', 'approved', 'closed')),
    FOREIGN KEY (company_id) REFERENCES companies (id) ON DELETE CASCADE
);

-- 5. applications table
CREATE TABLE applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    drive_id INTEGER NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('applied', 'shortlisted', 'selected', 'rejected')),
    FOREIGN KEY (student_id) REFERENCES students (id) ON DELETE CASCADE,
    FOREIGN KEY (drive_id) REFERENCES drives (id) ON DELETE CASCADE,
    UNIQUE(student_id, drive_id)
);