
-- FinPact Database Schema
-- MySQL 8.0+ (also runs on MariaDB 10.6+)
-- Owner: Jumana Mostafa Kamel

CREATE DATABASE IF NOT EXISTS finpact
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE finpact;

-- Drop existing tables in child-to-parent order
SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS shared_activity_log;
DROP TABLE IF EXISTS payment_reminders;
DROP TABLE IF EXISTS recurring_expenses;
DROP TABLE IF EXISTS settlements;
DROP TABLE IF EXISTS payment_records;
DROP TABLE IF EXISTS shared_expense_participants;
DROP TABLE IF EXISTS shared_expenses;
DROP TABLE IF EXISTS budget_notifications;
DROP TABLE IF EXISTS category_budget_limits;
DROP TABLE IF EXISTS budgets;
DROP TABLE IF EXISTS personal_expenses;
DROP TABLE IF EXISTS expense_categories;
DROP TABLE IF EXISTS users;

SET FOREIGN_KEY_CHECKS = 1;

-- 1. Users
CREATE TABLE users (
    userId INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    email VARCHAR(100) NOT NULL,
    passwordHash VARCHAR(255) NOT NULL,
    passwordChangedAt DATETIME NULL,            -- FR-21 (bonus): older sessions are ended

    CONSTRAINT uq_users_email UNIQUE (email)
) ENGINE=InnoDB;

-- 2. Expense Categories
CREATE TABLE expense_categories (
    categoryId INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(30) NOT NULL,

    CONSTRAINT uq_expense_categories_name UNIQUE (name)
) ENGINE=InnoDB;

-- 3. Personal Expenses
CREATE TABLE personal_expenses (
    expenseId INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    amount DECIMAL(12,2) NOT NULL,
    `date` DATE NOT NULL,
    description VARCHAR(255) NULL,
    userId INT UNSIGNED NOT NULL,
    categoryId INT UNSIGNED NOT NULL,

    INDEX idx_personal_expenses_user_date (userId, `date`),
    INDEX idx_personal_expenses_category (categoryId),

    CONSTRAINT chk_personal_expenses_amount
        CHECK (amount BETWEEN 0.01 AND 1000000.00),

    CONSTRAINT fk_personal_expenses_user
        FOREIGN KEY (userId) REFERENCES users(userId),

    CONSTRAINT fk_personal_expenses_category
        FOREIGN KEY (categoryId)
        REFERENCES expense_categories(categoryId)
) ENGINE=InnoDB;

-- 4. Budgets
CREATE TABLE budgets (
    budgetId INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    totalAmount DECIMAL(12,2) NOT NULL,
    period CHAR(7) NOT NULL,
    userId INT UNSIGNED NOT NULL,

    CONSTRAINT uq_budgets_user_period
        UNIQUE (userId, period),

    CONSTRAINT chk_budgets_total_amount
        CHECK (totalAmount BETWEEN 0.01 AND 1000000.00),

    INDEX idx_budgets_user (userId),

    CONSTRAINT fk_budgets_user
        FOREIGN KEY (userId) REFERENCES users(userId)
) ENGINE=InnoDB;

-- 5. Category Budget Limits
CREATE TABLE category_budget_limits (
    limitId INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    limitAmount DECIMAL(12,2) NOT NULL,
    budgetId INT UNSIGNED NOT NULL,
    categoryId INT UNSIGNED NOT NULL,

    CONSTRAINT uq_category_budget
        UNIQUE (budgetId, categoryId),

    CONSTRAINT chk_category_limit_amount
        CHECK (limitAmount BETWEEN 0.01 AND 1000000.00),

    INDEX idx_category_limits_category (categoryId),

    CONSTRAINT fk_category_limits_budget
        FOREIGN KEY (budgetId)
        REFERENCES budgets(budgetId)
        ON DELETE CASCADE,

    CONSTRAINT fk_category_limits_category
        FOREIGN KEY (categoryId)
        REFERENCES expense_categories(categoryId)
) ENGINE=InnoDB;

-- 6. Budget Notifications
CREATE TABLE budget_notifications (
    notificationId INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    message VARCHAR(255) NOT NULL,
    createdAt DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    thresholdReached TINYINT NOT NULL,
    isRead BOOLEAN NOT NULL DEFAULT FALSE,
    budgetId INT UNSIGNED NOT NULL,
    limitId INT UNSIGNED NULL,

    CONSTRAINT chk_notification_threshold
        CHECK (thresholdReached IN (80, 100)),

    INDEX idx_notifications_budget (budgetId),
    INDEX idx_notifications_limit (limitId),

    CONSTRAINT fk_notifications_budget
        FOREIGN KEY (budgetId) REFERENCES budgets(budgetId),

    CONSTRAINT fk_notifications_limit
        FOREIGN KEY (limitId)
        REFERENCES category_budget_limits(limitId)
        ON DELETE SET NULL
) ENGINE=InnoDB;

-- 7. Shared Expenses
CREATE TABLE shared_expenses (
    sharedExpenseId INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(100) NOT NULL,
    totalAmount DECIMAL(12,2) NOT NULL,
    `date` DATE NOT NULL,
    description VARCHAR(255) NULL,
    creatorId INT UNSIGNED NOT NULL,

    CONSTRAINT chk_shared_expenses_total
        CHECK (totalAmount BETWEEN 0.01 AND 1000000.00),

    INDEX idx_shared_expenses_creator (creatorId),

    CONSTRAINT fk_shared_expenses_creator
        FOREIGN KEY (creatorId) REFERENCES users(userId)
) ENGINE=InnoDB;

-- 8. Shared Expense Participants
CREATE TABLE shared_expense_participants (
    participantId INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    shareAmount DECIMAL(12,2) NOT NULL,
    sharedExpenseId INT UNSIGNED NOT NULL,
    userId INT UNSIGNED NOT NULL,

    CONSTRAINT uq_shared_expense_participant
        UNIQUE (sharedExpenseId, userId),

    CONSTRAINT chk_participant_share
        CHECK (shareAmount BETWEEN 0.01 AND 1000000.00),

    INDEX idx_participants_user (userId),

    CONSTRAINT fk_participants_shared_expense
        FOREIGN KEY (sharedExpenseId)
        REFERENCES shared_expenses(sharedExpenseId)
        ON DELETE CASCADE,

    CONSTRAINT fk_participants_user
        FOREIGN KEY (userId) REFERENCES users(userId)
) ENGINE=InnoDB;

-- 9. Payment Records
CREATE TABLE payment_records (
    paymentId INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    amount DECIMAL(12,2) NOT NULL,
    paymentDate DATE NOT NULL,
    description VARCHAR(255) NULL,
    sharedExpenseId INT UNSIGNED NOT NULL,
    payerId INT UNSIGNED NOT NULL,

    CONSTRAINT chk_payment_amount
        CHECK (amount BETWEEN 0.01 AND 1000000.00),

    INDEX idx_payments_shared_expense (sharedExpenseId),
    INDEX idx_payments_payer (payerId),

    CONSTRAINT fk_payments_shared_expense
        FOREIGN KEY (sharedExpenseId)
        REFERENCES shared_expenses(sharedExpenseId),

    CONSTRAINT fk_payments_payer
        FOREIGN KEY (payerId) REFERENCES users(userId)
) ENGINE=InnoDB;

-- 10. Settlements
CREATE TABLE settlements (
    settlementId INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    amount DECIMAL(12,2) NOT NULL,
    settlementDate DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status ENUM('Pending', 'Confirmed', 'Rejected')
        NOT NULL DEFAULT 'Pending',
    sharedExpenseId INT UNSIGNED NOT NULL,
    payerId INT UNSIGNED NOT NULL,
    receiverId INT UNSIGNED NOT NULL,

    CONSTRAINT chk_settlement_amount
        CHECK (amount BETWEEN 0.01 AND 1000000.00),

    CONSTRAINT chk_settlement_different_users
        CHECK (payerId <> receiverId),

    INDEX idx_settlements_shared_expense (sharedExpenseId),
    INDEX idx_settlements_payer (payerId),
    INDEX idx_settlements_receiver (receiverId),

    CONSTRAINT fk_settlements_shared_expense
        FOREIGN KEY (sharedExpenseId)
        REFERENCES shared_expenses(sharedExpenseId),

    CONSTRAINT fk_settlements_payer
        FOREIGN KEY (payerId) REFERENCES users(userId),

    CONSTRAINT fk_settlements_receiver
        FOREIGN KEY (receiverId) REFERENCES users(userId)
) ENGINE=InnoDB;

-- ===================================================================== Bonus (SRS v2.0)
-- 11. Recurring monthly expenses (FR-23)
CREATE TABLE recurring_expenses (
    recurringId INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    amount DECIMAL(12,2) NOT NULL,
    categoryId INT UNSIGNED NOT NULL,
    description VARCHAR(255) NULL,
    dayOfMonth TINYINT UNSIGNED NOT NULL,
    startPeriod CHAR(7) NOT NULL,
    lastGeneratedPeriod CHAR(7) NULL,
    isActive BOOLEAN NOT NULL DEFAULT TRUE,
    userId INT UNSIGNED NOT NULL,

    CONSTRAINT check_recurring_day CHECK (dayOfMonth BETWEEN 1 AND 28),
    CONSTRAINT check_recurring_amount CHECK (amount BETWEEN 0.01 AND 1000000.00),
    INDEX idx_recurring_user (userId),
    CONSTRAINT fk_recurring_category FOREIGN KEY (categoryId) REFERENCES expense_categories(categoryId),
    CONSTRAINT fk_recurring_user FOREIGN KEY (userId) REFERENCES users(userId) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 12. Settlement reminders (FR-24)
CREATE TABLE payment_reminders (
    reminderId INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    sharedExpenseId INT UNSIGNED NOT NULL,
    fromUserId INT UNSIGNED NOT NULL,
    toUserId INT UNSIGNED NOT NULL,
    amount DECIMAL(12,2) NOT NULL,
    createdAt DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    isRead BOOLEAN NOT NULL DEFAULT FALSE,

    CONSTRAINT chk_reminder_different_users CHECK (fromUserId <> toUserId),
    INDEX idx_reminder_pair (sharedExpenseId, toUserId, createdAt),
    INDEX idx_reminder_to (toUserId),
    CONSTRAINT fk_reminder_expense FOREIGN KEY (sharedExpenseId)
        REFERENCES shared_expenses(sharedExpenseId) ON DELETE CASCADE,
    CONSTRAINT fk_reminder_from FOREIGN KEY (fromUserId) REFERENCES users(userId),
    CONSTRAINT fk_reminder_to FOREIGN KEY (toUserId) REFERENCES users(userId)
) ENGINE=InnoDB;

-- 13. Shared-expense activity log (FR-25)
CREATE TABLE shared_activity_log (
    activityId INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    sharedExpenseId INT UNSIGNED NOT NULL,
    userId INT UNSIGNED NOT NULL,
    action ENUM('created', 'edited', 'participant_added', 'participant_removed', 'payment_recorded',
                'settlement_recorded', 'settlement_confirmed', 'settlement_rejected', 'reminder_sent') NOT NULL,
    detail VARCHAR(200) NULL,
    createdAt DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    INDEX idx_activity_expense_created (sharedExpenseId, createdAt),
    INDEX idx_activity_user (userId),
    CONSTRAINT fk_activity_expense FOREIGN KEY (sharedExpenseId)
        REFERENCES shared_expenses(sharedExpenseId) ON DELETE CASCADE,
    CONSTRAINT fk_activity_user FOREIGN KEY (userId) REFERENCES users(userId)
) ENGINE=InnoDB;

