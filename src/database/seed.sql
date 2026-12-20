
-- FinPact Seed Data
-- MySQL 8.0+ (also runs on MariaDB 10.6+)
-- Owner: Jumana Mostafa Kamel

USE finpact;

-- 1. Fixed Expense Categories
INSERT INTO expense_categories (categoryId, name) VALUES
(1, 'Food'),
(2, 'Transportation'),
(3, 'Shopping'),
(4, 'Bills'),
(5, 'Entertainment'),
(6, 'Education'),
(7, 'Other');

-- 2. Demo Users
-- Shared demo password: FinPactDemo1
-- Passwords are stored as bcrypt hashes.

INSERT INTO users (userId, name, email, passwordHash) VALUES
(1, 'Mohammed', 'mohammed@finpact.com',
 '$2b$12$s2BXjKnwLFr23d5hkW0STuivlF9kXN8p7fvnf8mTG34hB02O9AU8K'),
(2, 'Jumana', 'jumana@finpact.com',
 '$2b$12$QEzQrLr9CiBwgqa1i5UKruRGDsDsQ/dpvJNJYQkSwZTI88ZA1P7bW'),
(3, 'Haneen', 'haneen@finpact.com',
 '$2b$12$wwvhsB7PIYt44ay6bOUxhO92gEklF5VBsHy6Zfosq/zXnX6zpSi4u');

-- 3. Personal Expenses
-- 10 expenses per demo user, across two months.

INSERT INTO personal_expenses
(expenseId, amount, `date`, description, userId, categoryId)
VALUES
-- Mohammed
(1, 120.00, '2026-10-02', 'Lunch', 1, 1),
(2, 45.00, '2026-10-04', 'Bus', 1, 2),
(3, 350.00, '2026-10-08', 'Clothes', 1, 3),
(4, 200.00, '2026-10-12', 'Internet bill', 1, 4),
(5, 90.00, '2026-10-16', 'Cinema', 1, 5),
(6, 150.00, '2026-11-02', 'Groceries', 1, 1),
(7, 60.00, '2026-11-05', 'Taxi', 1, 2),
(8, 500.00, '2026-11-09', 'Books', 1, 6),
(9, 250.00, '2026-11-14', 'Electricity bill', 1, 4),
(10, 75.00, '2026-11-20', 'Coffee', 1, 1),

-- Jumana
(11, 100.00, '2026-10-03', 'Breakfast', 2, 1),
(12, 35.00, '2026-10-06', 'Metro', 2, 2),
(13, 420.00, '2026-10-10', 'Shopping', 2, 3),
(14, 180.00, '2026-10-13', 'Phone bill', 2, 4),
(15, 110.00, '2026-10-19', 'Movie', 2, 5),
(16, 130.00, '2026-11-01', 'Dinner', 2, 1),
(17, 55.00, '2026-11-07', 'Transport', 2, 2),
(18, 300.00, '2026-11-11', 'Course materials', 2, 6),
(19, 220.00, '2026-11-16', 'Water bill', 2, 4),
(20, 80.00, '2026-11-22', 'Snacks', 2, 1),

-- Haneen
(21, 140.00, '2026-10-01', 'Groceries', 3, 1),
(22, 50.00, '2026-10-05', 'Bus', 3, 2),
(23, 280.00, '2026-10-09', 'Accessories', 3, 3),
(24, 190.00, '2026-10-14', 'Internet', 3, 4),
(25, 95.00, '2026-10-20', 'Entertainment', 3, 5),
(26, 160.00, '2026-11-03', 'Food', 3, 1),
(27, 40.00, '2026-11-06', 'Metro', 3, 2),
(28, 450.00, '2026-11-12', 'Study books', 3, 6),
(29, 230.00, '2026-11-17', 'Electricity', 3, 4),
(30, 65.00, '2026-11-23', 'Other expenses', 3, 7);

-- 4. Shared Expenses
INSERT INTO shared_expenses
(sharedExpenseId, title, totalAmount, `date`, description, creatorId)
VALUES
(1, 'Team Dinner', 100.00, '2026-11-25',
 'Equal split among three users', 1),
(2, 'Weekend Trip', 300.00, '2026-11-27',
 'Custom split among three users', 2),
(3, 'Apartment Internet', 150.00, '2026-12-01',
 'Paid by Haneen, not settled yet', 3);

-- 5. Shared Expense Participants
-- Equal split: the leftover piaster goes to the creator (FR-11):
--   100.00 / 3 = 33.34 (creator, user 1) + 33.33 + 33.33
-- Custom split: 100 + 120 + 80 = 300.00
-- Equal split: 150.00 / 3 = 50.00 each (creator, user 3)

INSERT INTO shared_expense_participants
(participantId, shareAmount, sharedExpenseId, userId)
VALUES
(1, 33.34, 1, 1),
(2, 33.33, 1, 2),
(3, 33.33, 1, 3),
(4, 100.00, 2, 1),
(5, 120.00, 2, 2),
(6, 80.00, 2, 3),
(7, 50.00, 3, 3),
(8, 50.00, 3, 1),
(9, 50.00, 3, 2);

-- 6. Payment Records
INSERT INTO payment_records
(paymentId, amount, paymentDate, description, sharedExpenseId, payerId)
VALUES
(1, 33.34, '2026-11-26', 'Dinner payment', 1, 1),
(2, 33.33, '2026-11-26', 'Dinner payment', 1, 2),
(3, 33.33, '2026-11-26', 'Dinner payment', 1, 3),
(4, 100.00, '2026-11-28', 'Trip payment', 2, 1),
(5, 120.00, '2026-11-28', 'Trip payment', 2, 2),
(6, 80.00, '2026-11-28', 'Trip payment', 2, 3),
(7, 150.00, '2026-12-01', 'Paid the provider', 3, 3);
