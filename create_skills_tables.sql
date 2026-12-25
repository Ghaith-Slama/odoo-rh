-- SQL script to manually create Skills tables in PostgreSQL
-- Run this if Odoo module upgrade times out

-- 1. Skill Categories table
CREATE TABLE IF NOT EXISTS hr_skill_custom_category (
    id SERIAL PRIMARY KEY,
    name VARCHAR NOT NULL,
    code VARCHAR,
    description TEXT,
    sequence INTEGER DEFAULT 10,
    color INTEGER DEFAULT 0,
    create_uid INTEGER REFERENCES res_users(id),
    write_uid INTEGER REFERENCES res_users(id),
    create_date TIMESTAMP,
    write_date TIMESTAMP
);

-- 2. Skills table
CREATE TABLE IF NOT EXISTS hr_skill_custom (
    id SERIAL PRIMARY KEY,
    name VARCHAR NOT NULL,
    category_id INTEGER REFERENCES hr_skill_custom_category(id),
    description TEXT,
    active BOOLEAN DEFAULT TRUE,
    create_uid INTEGER REFERENCES res_users(id),
    write_uid INTEGER REFERENCES res_users(id),
    create_date TIMESTAMP,
    write_date TIMESTAMP
);

-- 3. Skill Levels table
CREATE TABLE IF NOT EXISTS hr_skill_level_custom (
    id SERIAL PRIMARY KEY,
    skill_id INTEGER REFERENCES hr_skill_custom(id) ON DELETE CASCADE,
    name VARCHAR NOT NULL,
    level_value INTEGER NOT NULL,
    description TEXT,
    sequence INTEGER DEFAULT 10,
    color INTEGER DEFAULT 0,
    create_uid INTEGER REFERENCES res_users(id),
    write_uid INTEGER REFERENCES res_users(id),
    create_date TIMESTAMP,
    write_date TIMESTAMP
);

-- 4. Employee Skills table (many2many between employees and skills)
CREATE TABLE IF NOT EXISTS hr_employee_skill_custom (
    id SERIAL PRIMARY KEY,
    employee_id INTEGER REFERENCES hr_employee(id) ON DELETE CASCADE,
    skill_id INTEGER REFERENCES hr_skill_custom(id) ON DELETE CASCADE,
    level_id INTEGER REFERENCES hr_skill_level_custom(id),
    years_of_experience INTEGER DEFAULT 0,
    acquired_date DATE,
    is_certified BOOLEAN DEFAULT FALSE,
    certification_name VARCHAR,
    certification_issuer VARCHAR,
    certification_number VARCHAR,
    certification_date DATE,
    certification_expiry DATE,
    notes TEXT,
    create_uid INTEGER REFERENCES res_users(id),
    write_uid INTEGER REFERENCES res_users(id),
    create_date TIMESTAMP,
    write_date TIMESTAMP
);

-- 5. Training table
CREATE TABLE IF NOT EXISTS hr_training (
    id SERIAL PRIMARY KEY,
    name VARCHAR NOT NULL,
    description TEXT,
    training_provider VARCHAR,
    location VARCHAR,
    date_start TIMESTAMP,
    date_end TIMESTAMP,
    duration_hours NUMERIC(16,2),
    cost NUMERIC(16,2),
    currency_id INTEGER REFERENCES res_currency(id),
    state VARCHAR DEFAULT 'planned',
    notes TEXT,
    create_uid INTEGER REFERENCES res_users(id),
    write_uid INTEGER REFERENCES res_users(id),
    create_date TIMESTAMP,
    write_date TIMESTAMP
);

-- 6. Many2many: Training <-> Skills
CREATE TABLE IF NOT EXISTS hr_training_skill_rel (
    training_id INTEGER REFERENCES hr_training(id) ON DELETE CASCADE,
    skill_id INTEGER REFERENCES hr_skill_custom(id) ON DELETE CASCADE,
    PRIMARY KEY (training_id, skill_id)
);

-- 7. Many2many: Training <-> Employees
CREATE TABLE IF NOT EXISTS hr_training_employee_rel (
    training_id INTEGER REFERENCES hr_training(id) ON DELETE CASCADE,
    employee_id INTEGER REFERENCES hr_employee(id) ON DELETE CASCADE,
    PRIMARY KEY (training_id, employee_id)
);

-- Insert demo data
INSERT INTO hr_skill_custom_category (name, code, sequence, create_date) VALUES
    ('Technical', 'TECH', 10, NOW()),
    ('Soft Skills', 'SOFT', 20, NOW()),
    ('Languages', 'LANG', 30, NOW()),
    ('Certifications', 'CERT', 40, NOW()),
    ('Tools', 'TOOLS', 50, NOW())
ON CONFLICT DO NOTHING;

-- Get category IDs (will vary, so this is示意 示意)
-- You'd need to adjust IDs after checking what was inserted
