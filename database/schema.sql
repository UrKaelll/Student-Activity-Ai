CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS activities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    activity_date TEXT NOT NULL,

    sleep_duration REAL NOT NULL DEFAULT 0,
    lecture_duration REAL NOT NULL DEFAULT 0,
    self_study_duration REAL NOT NULL DEFAULT 0,
    assignment_duration REAL NOT NULL DEFAULT 0,
    entertainment_duration REAL NOT NULL DEFAULT 0,
    social_media_duration REAL NOT NULL DEFAULT 0,
    exercise_duration REAL NOT NULL DEFAULT 0,
    other_duration REAL NOT NULL DEFAULT 0,

    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
        REFERENCES users(id)
        ON DELETE CASCADE,

    UNIQUE (user_id, activity_date),

    CHECK (sleep_duration BETWEEN 0 AND 24),
    CHECK (lecture_duration BETWEEN 0 AND 24),
    CHECK (self_study_duration BETWEEN 0 AND 24),
    CHECK (assignment_duration BETWEEN 0 AND 24),
    CHECK (entertainment_duration BETWEEN 0 AND 24),
    CHECK (social_media_duration BETWEEN 0 AND 24),
    CHECK (exercise_duration BETWEEN 0 AND 24),
    CHECK (other_duration BETWEEN 0 AND 24)
);

CREATE TABLE IF NOT EXISTS activity_sources (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    activity_id INTEGER NOT NULL,
    source_type TEXT NOT NULL
        CHECK (source_type IN ('manual', 'smartphone')),
    source_reference TEXT,
    collected_at TEXT DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (activity_id)
        REFERENCES activities(id)
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS cluster_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    date_start TEXT NOT NULL,
    date_end TEXT NOT NULL,
    cluster_label INTEGER NOT NULL,
    silhouette_score REAL,
    model_version TEXT NOT NULL,
    analyzed_at TEXT DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
        REFERENCES users(id)
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS recommendations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cluster_result_id INTEGER NOT NULL,
    recommendation_text TEXT NOT NULL,
    category TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (cluster_result_id)
        REFERENCES cluster_results(id)
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS goals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    activity_name TEXT NOT NULL,
    target_duration REAL NOT NULL,
    target_date TEXT NOT NULL,
    status TEXT DEFAULT 'active'
        CHECK (status IN ('active', 'completed', 'paused')),
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
        REFERENCES users(id)
        ON DELETE CASCADE,

    CHECK (target_duration >= 0)
);

-- Menyimpan hasil pengelompokan setiap tanggal aktivitas
CREATE TABLE IF NOT EXISTS cluster_assignments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cluster_result_id INTEGER NOT NULL,
    activity_date TEXT NOT NULL,
    cluster_label INTEGER NOT NULL,

    FOREIGN KEY (cluster_result_id)
        REFERENCES cluster_results(id)
        ON DELETE CASCADE,

    UNIQUE (cluster_result_id, activity_date)
);
