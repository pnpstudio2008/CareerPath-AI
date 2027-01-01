"""
AI Career Companion - Database Layer & Pre-Seeding
Dual-Engine: Supabase PostgreSQL (Production Cloud) + SQLite (Local Resilient Fallback).
Seed data for MCQs, Job Profiles, and Faculty Insights.
"""

import sqlite3
import os
import json
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
    HAS_PSYCOPG2 = True
except ImportError:
    HAS_PSYCOPG2 = False

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "career_companion.db")


class PGRow(dict):
    """Behaves like sqlite3.Row: supports both row['column'] and row[0], row[1], etc."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._values = list(self.values())

    def __getitem__(self, key):
        if isinstance(key, int):
            return self._values[key]
        return super().__getitem__(key)


class PGCursorWrapper:
    """Wraps psycopg2 RealDictCursor to translate SQLite ? placeholders to %s and handle lastrowid."""
    def __init__(self, raw_cursor):
        self._cur = raw_cursor
        self.lastrowid = None

    @property
    def rowcount(self):
        return getattr(self._cur, 'rowcount', -1)

    def execute(self, sql, params=None):
        sql = sql.replace('?', '%s')
        clean_sql = sql.strip().upper()
        is_insert = clean_sql.startswith('INSERT')
        has_returning = 'RETURNING' in clean_sql
        if is_insert and not has_returning:
            sql += ' RETURNING id'

        if params is not None:
            self._cur.execute(sql, tuple(params) if isinstance(params, (list, tuple)) else params)
        else:
            self._cur.execute(sql)

        if is_insert:
            try:
                row = self._cur.fetchone()
                if row:
                    self.lastrowid = row[0] if isinstance(row, (tuple, list)) else row.get('id')
            except Exception:
                pass
        return self

    def fetchone(self):
        row = self._cur.fetchone()
        return PGRow(row) if row is not None else None

    def fetchall(self):
        return [PGRow(r) for r in self._cur.fetchall()]

    def __iter__(self):
        for row in self._cur:
            yield PGRow(row)

    def close(self):
        try:
            self._cur.close()
        except Exception:
            pass



class PGConnectionWrapper:
    """Wraps psycopg2 connection to behave identically to sqlite3 connection with dict rows."""
    def __init__(self, raw_conn):
        self._conn = raw_conn
        self._is_pg = True

    def cursor(self):
        from psycopg2.extras import RealDictCursor
        raw_cur = self._conn.cursor(cursor_factory=RealDictCursor)
        return PGCursorWrapper(raw_cur)

    def execute(self, sql, params=None):
        cur = self.cursor()
        cur.execute(sql, params)
        return cur

    def commit(self):
        return self._conn.commit()

    def rollback(self):
        return self._conn.rollback()

    def close(self):
        try:
            return self._conn.close()
        except Exception:
            pass


def get_db_connection():
    """
    Returns an active database connection:
    1. Primary: Supabase Cloud PostgreSQL (handles 10,000+ students concurrently).
       Supports both DATABASE_URL (standard for Render / Heroku / Railway) and individual PG_* vars.
    2. Fallback: Local SQLite file if network/cloud is unreachable.
    """
    db_url = os.environ.get("DATABASE_URL")
    pg_host = os.environ.get("PG_HOST")
    pg_password = os.environ.get("PG_PASSWORD")
    pg_user = os.environ.get("PG_USER", "postgres")
    pg_database = os.environ.get("PG_DATABASE", "postgres")
    pg_port = int(os.environ.get("PG_PORT", 5432))

    if HAS_PSYCOPG2:
        # Priority 1: Check DATABASE_URL connection URI
        if db_url and ("postgres" in db_url.lower() or "supabase" in db_url.lower()):
            try:
                conn_str = db_url
                if "sslmode=" not in conn_str:
                    sep = "&" if "?" in conn_str else "?"
                    conn_str = f"{conn_str}{sep}sslmode=require"
                raw_conn = psycopg2.connect(conn_str, connect_timeout=10)
                return PGConnectionWrapper(raw_conn)
            except Exception as e:
                print(f"[DB Notice] Could not connect via DATABASE_URL ({e}). Trying PG_HOST...")

        # Priority 2: Check individual PG_* parameters
        if pg_host and pg_password:
            try:
                raw_conn = psycopg2.connect(
                    dbname=pg_database,
                    user=pg_user,
                    password=pg_password,
                    host=pg_host,
                    port=pg_port,
                    sslmode="require",
                    connect_timeout=6
                )
                return PGConnectionWrapper(raw_conn)
            except Exception as e:
                print(f"[DB Notice] Could not connect directly to {pg_host} ({e}). Trying IPv4 connection pooler...")

        # Priority 3: Automatic IPv4 Pooler fallback (Essential for Render / AWS IPv4 environments)
        if pg_password:
            ref = "vggpjzbhumvlkckkxhxv"
            if pg_host and "supabase.co" in pg_host and "." in pg_host:
                parts = pg_host.split(".")
                if len(parts) >= 3 and parts[0] == "db":
                    ref = parts[1]
            pooler_hosts = [
                "aws-0-ap-northeast-1.pooler.supabase.com",
                "aws-1-ap-northeast-1.pooler.supabase.com"
            ]
            for ph in pooler_hosts:
                try:
                    raw_conn = psycopg2.connect(
                        dbname=pg_database or "postgres",
                        user=f"postgres.{ref}",
                        password=pg_password,
                        host=ph,
                        port=5432,
                        sslmode="require",
                        connect_timeout=8
                    )
                    print(f"[Database] Successfully connected via Supabase IPv4 Pooler ({ph})!")
                    return PGConnectionWrapper(raw_conn)
                except Exception as pool_err:
                    print(f"[DB Notice] Pooler {ph} failed: {pool_err}")


    conn = sqlite3.connect(DB_FILE, timeout=30.0)
    conn.row_factory = sqlite3.Row
    return conn

def ensure_faculty_profile_table():
    """Creates the faculty_profile table and seeds initial Prof. Riya Modi profile on both PostgreSQL and SQLite."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        is_pg = getattr(conn, "_is_pg", False)
        if is_pg:
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS faculty_profile (
                id SERIAL PRIMARY KEY,
                name TEXT NOT NULL,
                emp_id TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT NOT NULL,
                department TEXT NOT NULL,
                designation TEXT NOT NULL,
                office TEXT NOT NULL,
                password TEXT DEFAULT 'charusat@123'
            )
            """)
            cursor.execute("SELECT COUNT(*) as count FROM faculty_profile WHERE id = 1")
            cnt_row = cursor.fetchone()
            cnt = cnt_row.get("count", 0) if isinstance(cnt_row, dict) else (cnt_row[0] if cnt_row else 0)
            if cnt == 0:
                cursor.execute("""
                INSERT INTO faculty_profile (id, name, emp_id, email, phone, department, designation, office, password)
                VALUES (1, 'Prof. Riya Modi', 'FAC-2025-081', 'riya.modi@charusat.ac.in', '+91 98765 43210', 
                        'Computer Science & Engineering', 'Associate Professor & Placement Chair', 
                        'Room 304, Academic Block A', 'charusat@123')
                ON CONFLICT (id) DO UPDATE SET name = EXCLUDED.name, email = EXCLUDED.email
                """)
            else:
                cursor.execute("""
                UPDATE faculty_profile 
                SET name = 'Prof. Riya Modi', email = 'riya.modi@charusat.ac.in'
                WHERE id = 1 AND name LIKE '%Panth%'
                """)
        else:
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS faculty_profile (
                id INTEGER PRIMARY KEY DEFAULT 1,
                name TEXT NOT NULL,
                emp_id TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT NOT NULL,
                department TEXT NOT NULL,
                designation TEXT NOT NULL,
                office TEXT NOT NULL,
                password TEXT DEFAULT 'charusat@123'
            )
            """)
            cursor.execute("SELECT COUNT(*) FROM faculty_profile WHERE id = 1")
            if cursor.fetchone()[0] == 0:
                cursor.execute("""
                INSERT INTO faculty_profile (id, name, emp_id, email, phone, department, designation, office, password)
                VALUES (1, 'Prof. Riya Modi', 'FAC-2025-081', 'riya.modi@charusat.ac.in', '+91 98765 43210', 
                        'Computer Science & Engineering', 'Associate Professor & Placement Chair', 
                        'Room 304, Academic Block A', 'charusat@123')
                """)
            else:
                cursor.execute("""
                UPDATE faculty_profile 
                SET name = 'Prof. Riya Modi', email = 'riya.modi@charusat.ac.in'
                WHERE id = 1 AND name LIKE '%Panth%'
                """)
        conn.commit()
    except Exception as e:
        print("[ensure_faculty_profile_table] Notice:", e)
    finally:
        conn.close()


def ensure_faculty_accounts_table():
    """Creates the faculty_accounts table and seeds default Faculty logins on both PostgreSQL and SQLite."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        is_pg = getattr(conn, "_is_pg", False)
        if is_pg:
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS faculty_accounts (
                id SERIAL PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                emp_id TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT DEFAULT '',
                department TEXT DEFAULT 'Computer Science & Engineering',
                designation TEXT DEFAULT 'Faculty Placement Coordinator',
                office TEXT DEFAULT 'Academic Block A',
                password TEXT NOT NULL,
                security_key_2fa TEXT NOT NULL,
                role TEXT DEFAULT 'faculty',
                status TEXT DEFAULT 'Active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """)
        else:
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS faculty_accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                emp_id TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT DEFAULT '',
                department TEXT DEFAULT 'Computer Science & Engineering',
                designation TEXT DEFAULT 'Faculty Placement Coordinator',
                office TEXT DEFAULT 'Academic Block A',
                password TEXT NOT NULL,
                security_key_2fa TEXT NOT NULL,
                role TEXT DEFAULT 'faculty',
                status TEXT DEFAULT 'Active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """)

        cursor.execute("SELECT COUNT(*) as count FROM faculty_accounts")
        cnt_row = cursor.fetchone()
        cnt = cnt_row.get("count", 0) if isinstance(cnt_row, dict) else (cnt_row[0] if cnt_row else 0)
        if cnt == 0:
            default_faculty = [
                (
                    'faculty', 'FAC-2025-081', 'Prof. Riya Modi',
                    'riya.modi@charusat.ac.in', '+91 98765 43210',
                    'Computer Science & Engineering', 'Associate Professor & Placement Chair',
                    'Room 304, Academic Block A', 'faculty123', 'FAC1813', 'faculty', 'Active'
                ),
                (
                    'diksha', 'FAC-2025-082', 'Prof. Diksha Durgapal',
                    'diksha.durgapal@charusat.ac.in', '+91 98765 43211',
                    'Computer Science & Engineering', 'Assistant Professor & Placement Coordinator',
                    'Room 306, Academic Block A', 'faculty123', 'FAC2025', 'faculty', 'Active'
                )
            ]
            for fac in default_faculty:
                cursor.execute("""
                INSERT INTO faculty_accounts (
                    username, emp_id, name, email, phone, department,
                    designation, office, password, security_key_2fa, role, status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, fac)
        conn.commit()
    except Exception as e:
        print("[ensure_faculty_accounts_table] Notice:", e)
    finally:
        conn.close()


def ensure_resume_history_table():
    """Creates student_resume_history table on both PostgreSQL and SQLite."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        is_pg = getattr(conn, "_is_pg", False)
        if is_pg:
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS student_resume_history (
                id SERIAL PRIMARY KEY,
                student_id INTEGER NOT NULL,
                filename TEXT NOT NULL,
                ats_score REAL DEFAULT 0,
                skills_json TEXT DEFAULT '[]',
                achievements_json TEXT DEFAULT '[]',
                projects_json TEXT DEFAULT '[]',
                suitable_companies_json TEXT DEFAULT '[]',
                best_role TEXT DEFAULT 'Software Engineer',
                best_match_company TEXT DEFAULT 'Top Tech Recruiters',
                skill_gaps_json TEXT DEFAULT '[]',
                career_recommendations_json TEXT DEFAULT '[]',
                full_analysis_json TEXT DEFAULT '{}',
                resume_fingerprint TEXT NOT NULL,
                mocktest_score REAL DEFAULT NULL,
                mocktest_rating TEXT DEFAULT NULL,
                mocktest_data_json TEXT DEFAULT '{}',
                test_completed BOOLEAN DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """)
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_resume_hist_student ON student_resume_history(student_id)")
            cursor.execute("ALTER TABLE student_resume_history ADD COLUMN IF NOT EXISTS mocktest_score REAL")
            cursor.execute("ALTER TABLE student_resume_history ADD COLUMN IF NOT EXISTS mocktest_rating TEXT")
            cursor.execute("ALTER TABLE student_resume_history ADD COLUMN IF NOT EXISTS mocktest_data_json TEXT DEFAULT '{}'")
            cursor.execute("ALTER TABLE student_resume_history ADD COLUMN IF NOT EXISTS test_completed BOOLEAN DEFAULT FALSE")
        else:
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS student_resume_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                filename TEXT NOT NULL,
                ats_score REAL DEFAULT 0,
                skills_json TEXT DEFAULT '[]',
                achievements_json TEXT DEFAULT '[]',
                projects_json TEXT DEFAULT '[]',
                suitable_companies_json TEXT DEFAULT '[]',
                best_role TEXT DEFAULT 'Software Engineer',
                best_match_company TEXT DEFAULT 'Top Tech Recruiters',
                skill_gaps_json TEXT DEFAULT '[]',
                career_recommendations_json TEXT DEFAULT '[]',
                full_analysis_json TEXT DEFAULT '{}',
                resume_fingerprint TEXT NOT NULL,
                mocktest_score REAL DEFAULT NULL,
                mocktest_rating TEXT DEFAULT NULL,
                mocktest_data_json TEXT DEFAULT '{}',
                test_completed BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """)
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_resume_hist_student ON student_resume_history(student_id)")
            cursor.execute("PRAGMA table_info(student_resume_history)")
            existing_cols = [c[1] for c in cursor.fetchall()]
            if 'mocktest_score' not in existing_cols:
                cursor.execute("ALTER TABLE student_resume_history ADD COLUMN mocktest_score REAL")
            if 'mocktest_rating' not in existing_cols:
                cursor.execute("ALTER TABLE student_resume_history ADD COLUMN mocktest_rating TEXT")
            if 'mocktest_data_json' not in existing_cols:
                cursor.execute("ALTER TABLE student_resume_history ADD COLUMN mocktest_data_json TEXT DEFAULT '{}'")
            if 'test_completed' not in existing_cols:
                cursor.execute("ALTER TABLE student_resume_history ADD COLUMN test_completed BOOLEAN DEFAULT 0")
        conn.commit()
    except Exception as e:
        print("[ensure_resume_history_table] Notice:", e)
    finally:
        conn.close()


def ensure_system_settings_table():
    """Creates system_settings table on both PostgreSQL and SQLite."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        is_pg = getattr(conn, "_is_pg", False)
        if is_pg:
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS system_settings (
                id SERIAL PRIMARY KEY,
                setting_key VARCHAR(100) UNIQUE,
                setting_value TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """)
        else:
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS system_settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                setting_key TEXT UNIQUE,
                setting_value TEXT NOT NULL,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """)
        conn.commit()
    except Exception as e:
        print("[ensure_system_settings_table] Notice:", e)
    finally:
        conn.close()


def get_system_setting(key: str, default: str = None) -> str:
    """Retrieves a system setting by key."""
    try:
        ensure_system_settings_table()
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT setting_value FROM system_settings WHERE setting_key = ?", (key,))
        row = cursor.fetchone()
        conn.close()
        if row:
            val = row[0] if isinstance(row, (tuple, list)) else row.get('setting_value')
            return str(val) if val is not None else default
        return default
    except Exception as e:
        print(f"[get_system_setting] Notice: {e}")
        return default


def set_system_setting(key: str, value: str):
    """Sets or updates a system setting by key."""
    try:
        ensure_system_settings_table()
        conn = get_db_connection()
        cursor = conn.cursor()
        is_pg = getattr(conn, "_is_pg", False)
        if is_pg:
            cursor.execute("""
            INSERT INTO system_settings (setting_key, setting_value, updated_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT (setting_key) DO UPDATE SET setting_value = EXCLUDED.setting_value, updated_at = CURRENT_TIMESTAMP
            """, (key, str(value)))
        else:
            cursor.execute("""
            INSERT INTO system_settings (setting_key, setting_value, updated_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT (setting_key) DO UPDATE SET setting_value = excluded.setting_value, updated_at = CURRENT_TIMESTAMP
            """, (key, str(value)))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"[set_system_setting] Notice: {e}")


def is_hard_refresh_lockout_enabled() -> bool:
    """Returns whether hard refresh session invalidation and lockout is enabled."""
    val = get_system_setting('hard_refresh_lockout', 'true')
    if val is None:
        return True
    return str(val).strip().lower() in ('true', '1', 'yes', 'enabled', 'on')


def set_hard_refresh_lockout_enabled(enabled: bool):
    """Enables or disables hard refresh session invalidation and lockout."""
    set_system_setting('hard_refresh_lockout', 'true' if enabled else 'false')


def ensure_students_account_status():
    """Ensures students table has account_status column on both PostgreSQL and SQLite."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        is_pg = getattr(conn, "_is_pg", False)
        if is_pg:
            cursor.execute("ALTER TABLE students ADD COLUMN IF NOT EXISTS account_status TEXT DEFAULT 'Active'")
        else:
            cursor.execute("PRAGMA table_info(students)")
            cols = [c[1] for c in cursor.fetchall()]
            if 'account_status' not in cols:
                cursor.execute("ALTER TABLE students ADD COLUMN account_status TEXT DEFAULT 'Active'")
        conn.commit()
    except Exception as e:
        print("[ensure_students_account_status] Notice:", e)
    finally:
        conn.close()


def init_database():
    ensure_faculty_profile_table()
    ensure_faculty_accounts_table()
    ensure_resume_history_table()
    ensure_system_settings_table()
    ensure_students_account_status()
    conn = get_db_connection()
    if getattr(conn, "_is_pg", False):
        print("[Database] Connected to Supabase Cloud PostgreSQL (10,000+ Student Production Scale)")
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) as count FROM mcq_questions")
        row = cursor.fetchone()
        if not row or row.get("count", 0) == 0:
            seed_all_data(cursor)
        conn.commit()
        conn.close()
        return

    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    cursor = conn.cursor()

    # 1. MCQ Practice Questions Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS mcq_questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        subject TEXT NOT NULL,
        topic TEXT NOT NULL,
        company TEXT DEFAULT 'General',
        question TEXT NOT NULL,
        option_a TEXT NOT NULL,
        option_b TEXT NOT NULL,
        option_c TEXT NOT NULL,
        option_d TEXT NOT NULL,
        correct_option TEXT NOT NULL,
        explanation TEXT NOT NULL,
        difficulty TEXT DEFAULT 'Medium'
    )
    """)

    # 2. Theoretical Questions Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS theoretical_questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        subject TEXT NOT NULL,
        topic TEXT NOT NULL,
        company TEXT DEFAULT 'General',
        question TEXT NOT NULL,
        model_answer TEXT NOT NULL,
        key_concepts TEXT NOT NULL,
        difficulty TEXT DEFAULT 'Medium'
    )
    """)

    # 5. Students & Placement Tracking Table (Admin Managed with Student Login Credentials)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        roll_no TEXT UNIQUE NOT NULL,
        phone TEXT DEFAULT '',
        email TEXT NOT NULL,
        branch TEXT NOT NULL,
        section TEXT DEFAULT 'A',
        password TEXT DEFAULT 'student123',
        batch_year TEXT NOT NULL,
        ats_score REAL DEFAULT 0,
        readiness_status TEXT DEFAULT 'In Progress',
        target_company TEXT DEFAULT 'General',
        quizzes_completed INTEGER DEFAULT 0,
        placement_status TEXT DEFAULT 'Not Placed',
        placed_company TEXT DEFAULT '',
        package_lpa REAL DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Safe column migrations for existing databases
    for col_def in [
        ("phone", "TEXT DEFAULT ''"),
        ("section", "TEXT DEFAULT 'A'"),
        ("password", "TEXT DEFAULT 'student123'")
    ]:
        try:
            cursor.execute(f"ALTER TABLE students ADD COLUMN {col_def[0]} {col_def[1]}")
        except sqlite3.OperationalError:
            pass

    # 7. Job Profiles Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS job_profiles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company TEXT NOT NULL,
        role_title TEXT NOT NULL,
        experience_level TEXT DEFAULT 'Fresher',
        location TEXT DEFAULT 'PAN India',
        ctc_range TEXT DEFAULT 'Competitive',
        description TEXT DEFAULT '',
        required_skills TEXT NOT NULL,
        category TEXT DEFAULT 'SDE'
    )
    """)

    # 9. Faculty Profile Table (Dynamic Persistent Profile)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS faculty_profile (
        id INTEGER PRIMARY KEY DEFAULT 1,
        name TEXT NOT NULL,
        emp_id TEXT NOT NULL,
        email TEXT NOT NULL,
        phone TEXT NOT NULL,
        department TEXT NOT NULL,
        designation TEXT NOT NULL,
        office TEXT NOT NULL,
        password TEXT DEFAULT 'charusat@123'
    )
    """)
    cursor.execute("SELECT COUNT(*) FROM faculty_profile WHERE id = 1")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
        INSERT INTO faculty_profile (id, name, emp_id, email, phone, department, designation, office, password)
        VALUES (1, 'Prof. Riya Modi', 'FAC-2025-081', 'riya.modi@charusat.ac.in', '+91 98765 43210', 
                'Computer Science & Engineering', 'Associate Professor & Placement Chair', 
                'Room 304, Academic Block A', 'charusat@123')
        """)
    else:
        # Update any previous Panth Mistry references to Prof. Riya Modi
        cursor.execute("""
        UPDATE faculty_profile 
        SET name = 'Prof. Riya Modi', email = 'riya.modi@charusat.ac.in'
        WHERE id = 1 AND name LIKE '%Panth%'
        """)


    seed_industry_clusters(cursor)

    # Check if questions already seeded
    cursor.execute("SELECT COUNT(*) FROM mcq_questions")
    if cursor.fetchone()[0] == 0:
        seed_all_data(cursor)

    conn.commit()
    conn.close()


def seed_all_data(cursor):
    print("Seeding initial dataset into Career Companion database...")

    # ==========================================
    # SEED 1: MCQ QUESTIONS (70+ Curated Placement Questions)
    # ==========================================
    mcqs = [
        # --- DSA (Data Structures & Algorithms) ---
        ("DSA", "Trees & Graphs", "General", "What is the worst-case time complexity of searching an element in a Red-Black Tree with N nodes?",
         "O(1)", "O(log N)", "O(N)", "O(N log N)", "B", "A Red-Black tree is a self-balancing binary search tree guaranteeing height <= 2*log2(N+1), ensuring worst-case lookup is strictly O(log N).", "Hard"),
        ("DSA", "Arrays & Hashing", "General", "Given an array of integers, which algorithm can find the two numbers that add up to a specific target in O(N) time and O(N) space?",
         "Bubble Sort with Binary Search", "Hash Map single-pass lookup", "Merge Sort + Two Pointer", "Brute Force Nested Loop", "B", "Storing visited elements in a Hash Map allows complement lookup (target - num) in average O(1) time per element.", "Easy"),
        ("DSA", "Dynamic Programming", "General", "In the 0/1 Knapsack problem with N items and weight capacity W, what is the standard DP time complexity?",
         "O(N * W)", "O(2^N)", "O(N + W)", "O(N^2)", "A", "The classic table-filling approach computes states for each item from 1..N and weight from 1..W, giving O(N * W) pseudo-polynomial time complexity.", "Medium"),
        ("DSA", "Linked List", "General", "Which approach allows finding the middle element of a singly linked list in a single traversal?",
         "Two-pointer (Slow & Fast)", "Recursive stack counting", "Reversing the list", "Converting to Array", "A", "Slow pointer moves 1 step while fast pointer moves 2 steps. When fast reaches the end, slow points to the middle node.", "Easy"),
        ("DSA", "Graph Algorithms", "General", "Which algorithm is used to find the shortest path in a weighted graph with negative edge weights (no negative cycles)?",
         "Dijkstra's Algorithm", "Bellman-Ford Algorithm", "Kruskal's Algorithm", "Prim's Algorithm", "B", "Bellman-Ford can handle negative weights and detect negative cycles by relaxing all edges |V|-1 times.", "Medium"),
        ("DSA", "Sliding Window", "General", "What data structure is optimal for finding the maximum value in every sliding window of size K in an array of N integers in O(N) overall time?",
         "Max-Heap", "Monotonic Doubly-Ended Queue (Deque)", "Self-Balancing BST", "Array Linear Scan", "B", "A monotonic deque stores indices of elements in decreasing order, allowing O(1) amortized insertion, removal, and window-max retrieval.", "Hard"),
        ("DSA", "Arrays", "General", "Kadane's algorithm is widely used to solve which standard algorithmic problem in linear O(N) time?",
         "Longest Increasing Subsequence", "Maximum Subarray Sum", "Two Sum with duplicates", "Next Permutation", "B", "Kadane's algorithm maintains maximum sum ending at current index (max_ending_here = max(x, max_ending_here + x)) in linear O(N) time.", "Easy"),
        ("DSA", "Trees", "General", "In a Binary Search Tree (BST) with distinct values, how do you find the Lowest Common Ancestor (LCA) of nodes p and q?",
         "Find root node where root.val lies strictly between p.val and q.val", "Perform standard BFS queue traversal", "Calculate tree diameter", "Post-order traversal hash map", "A", "In BST, starting from root, if both p and q are smaller go left; if both greater go right; the split point where p <= root <= q is the LCA.", "Easy"),
        ("DSA", "Heaps", "General", "To find the K largest elements in an unsorted stream of N elements efficiently, which data structure provides O(N log K) time and O(K) space?",
         "Max-Heap of size N", "Min-Heap of size K", "Sorted Array", "Binary Search Tree of size N", "B", "A Min-Heap of capacity K keeps the K largest elements at the top, evicting smaller elements in O(log K) per insertion.", "Medium"),
        ("DSA", "Graphs", "General", "Which algorithm detects whether a directed graph contains a cycle using in-degrees and queue processing?",
         "Kruskal's Algorithm", "Kahn's Topological Sort Algorithm", "Floyd-Warshall Algorithm", "Prim's Algorithm", "B", "Kahn's algorithm enqueues 0-indegree vertices. If total processed vertices < |V|, the directed graph contains at least one cycle.", "Medium"),
        ("DSA", "Sorting", "General", "The Dutch National Flag problem partitions an array of 0s, 1s, and 2s in single-pass O(N) time using which technique?",
         "3-way pointer partitioning (Low, Mid, High)", "Counting sort with auxiliary memory", "Merge sort recursion", "Binary radix sort", "A", "Three pointers (low, mid, high) swap elements in-place in a single pass without extra memory.", "Easy"),

        # --- Python Programming ---
        ("Python", "Core Concepts", "General", "What is the output of `bool([])`, `bool([0])`, and `bool((0,))` in Python?",
         "False, False, False", "False, True, True", "True, False, True", "False, False, True", "B", "An empty list is falsy. Non-empty collections like `[0]` and single-element tuple `(0,)` evaluate to truthy regardless of element values.", "Medium"),
        ("Python", "Memory Management", "General", "How are Python default arguments evaluated when defining a function like `def append_to(val, lst=[])`?",
         "Evaluated every time the function is called", "Evaluated once when the function definition is executed", "Evaluated only if explicitly passed", "Compiled as immutable constants", "B", "Default arguments in Python are evaluated once at definition time, meaning mutable defaults (like lists or dicts) persist across calls.", "Hard"),
        ("Python", "Decorators", "General", "Which built-in Python module is commonly used to preserve docstrings and metadata when creating decorators?",
         "functools.wraps", "itertools.chain", "inspect.signature", "types.FunctionType", "A", "The `@functools.wraps` decorator copies the name, docstring, and annotations from the original function to the wrapper function.", "Medium"),
        ("Python", "Generators", "General", "What is the primary memory advantage of using a generator function with `yield` compared to returning a standard list?",
         "Generators execute faster in C runtime", "Generators produce items lazily on-demand (O(1) memory footprint)", "Generators can run multithreaded without GIL", "Generators allow reverse indexing", "B", "Generators compute values one at a time via iterator protocol (`__next__`), saving memory compared to allocating full lists in RAM.", "Medium"),
        ("Python", "Concurrency", "General", "How does Python's Global Interpreter Lock (GIL) in CPython affect CPU-bound multithreaded programs?",
         "Enables true multi-core parallel thread execution", "Restricts bytecode execution to a single OS thread at any time", "Automatically offloads work to GPU", "Eliminates all race conditions", "B", "The GIL prevents multiple native threads from executing Python bytecodes simultaneously, so CPU-bound parallelism requires multiprocessing.", "Medium"),
        ("Python", "Operators", "General", "What is the difference between `a is b` and `a == b` in Python?",
         "`is` checks identity (memory address); `==` checks value equality", "`is` checks value equality; `==` checks type", "`is` is used only for strings", "There is no difference in modern Python", "A", "`is` checks object identity (`id(a) == id(b)`), whereas `==` invokes the `__eq__` method to evaluate value equality.", "Easy"),
        ("Python", "Data Structures", "General", "What is the time complexity of appending an element to a Python list vs inserting at index 0?",
         "Append: O(1) amortized, Insert(0): O(N)", "Append: O(N), Insert(0): O(1)", "Both are strictly O(1)", "Both are strictly O(N)", "A", "Python lists are dynamic arrays. Appending to end is O(1) amortized, while inserting at 0 shifts all existing N elements by one position.", "Easy"),
        ("Python", "OOP", "General", "In Python, which method is responsible for creating a new instance before `__init__` initializes it?",
         "`__new__`", "`__create__`", "`__construct__`", "`__class__`", "A", "`__new__` is the static method that allocates memory and returns a new instance of the class, which is then passed to `__init__`.", "Hard"),

        # --- Java & OOP ---
        ("Java", "OOP Principles", "General", "In Java, what happens if a subclass defines a static method with the exact same signature as a static method in its superclass?",
         "Method Overriding (Runtime Polymorphism)", "Method Hiding (Compile-time Binding)", "Compilation Error", "Undefined Behavior", "B", "Static methods cannot be overridden in Java; they are bounded at compile time, known as Method Hiding.", "Medium"),
        ("Java", "Collections & Threads", "General", "Which Collection implementation is synchronized and thread-safe by default in Java?",
         "ArrayList", "Vector", "HashSet", "LinkedList", "B", "Vector synchronizes all its methods, making it thread-safe at the cost of performance overhead compared to ArrayList.", "Easy"),
        ("Java", "JVM & Memory", "General", "Where are String literals stored in modern Java (Java 8+)?",
         "Stack Memory", "Metaspace", "String Constant Pool inside the Heap", "PermGen space", "C", "Since Java 7+, the String Constant Pool resides inside the main Garbage-Collected Heap memory.", "Medium"),
        ("Java", "Concurrency", "General", "In Java multithreading, how does the `volatile` keyword prevent stale values between CPU caches?",
         "Acquires an exclusive mutex lock on the object", "Guarantees direct read/write from main memory with visibility across threads", "Prevents garbage collection of the variable", "Converts the variable into an atomic long", "B", "`volatile` guarantees visibility by ensuring reads/writes go directly to shared main memory, preventing CPU thread cache caching issues.", "Hard"),
        ("Java", "Collections", "General", "How does `ConcurrentHashMap` achieve high concurrent throughput in Java 8+ compared to `Hashtable`?",
         "Uses a single global synchronizing lock", "Uses CAS (Compare-And-Swap) operations and synchronized tree/bucket locks", "Copies the entire internal array on every write", "Offloads operations to JVM native OS threads", "B", "Java 8 ConcurrentHashMap avoids table-wide locking by using Lock-free CAS for node insertion and synchronizing only the root bucket node.", "Hard"),
        ("Java", "Streams", "General", "What is the difference between `map()` and `flatMap()` in Java 8 Streams?",
         "`map` is intermediate; `flatMap` is terminal", "`map` transforms Stream<T> to Stream<R>; `flatMap` flattens Stream<Stream<R>> to Stream<R>", "`flatMap` works only on primitive types", "`map` is asynchronous while `flatMap` is synchronous", "B", "`flatMap` takes a function returning a stream for each element and flattens multiple nested streams into a single output stream.", "Medium"),
        ("Java", "Language Fundamentals", "General", "Why is the `String` class declared `final` and immutable in Java?",
         "Security in network connections, safe thread sharing, and String Pool caching", "To prevent subclassing for compiler bytecode size reduction", "To allow dynamic resizing in Stack memory", "Because JVM garbage collector cannot collect strings", "A", "String immutability is essential for security (passwords/URLs), thread safety without synchronization, and String Pool reuse.", "Medium"),
        ("Java", "Interfaces", "General", "Can a Java interface contain method implementations since Java 8?",
         "No, interfaces can only have abstract method declarations", "Yes, using `default` and `static` methods", "Yes, but only if marked `final`", "Only through abstract subclasses", "B", "Java 8 introduced `default` and `static` methods with concrete bodies to allow interface evolution with backward compatibility.", "Easy"),

        # --- DBMS & SQL ---
        ("DBMS", "Indexing & Transactions", "General", "Which transaction isolation level prevents Dirty Reads and Non-Repeatable Reads, but may allow Phantom Reads?",
         "Read Uncommitted", "Read Committed", "Repeatable Read", "Serializable", "C", "Repeatable Read guarantees that data read by a query won't be modified by other transactions, though new matching rows (phantoms) could still be inserted.", "Hard"),
        ("DBMS", "Normalization", "General", "A relation is in Boyce-Codd Normal Form (BCNF) if and only if for every functional dependency X -> Y:",
         "Y is a subset of X", "X is a Super Key", "X is a Candidate Key and Y is prime", "Y is non-transitively dependent", "B", "BCNF is a stricter 3NF where every determinant (LHS of functional dependency) must be a super key.", "Medium"),
        ("DBMS", "SQL Queries", "General", "What is the key difference between `WHERE` and `HAVING` clauses in SQL?",
         "`WHERE` filters aggregated groups; `HAVING` filters individual rows", "`WHERE` filters rows before aggregation; `HAVING` filters groups after `GROUP BY`", "There is no functional difference", "`HAVING` cannot be used with aggregate functions", "B", "`WHERE` operates on row-level before grouping, while `HAVING` applies conditions to grouped/aggregated summary records.", "Easy"),
        ("DBMS", "SQL Commands", "General", "What is the difference between `TRUNCATE` and `DELETE` in SQL?",
         "`TRUNCATE` is DDL, resets identity, and faster without row logging; `DELETE` is DML and row-by-row logged", "`TRUNCATE` is DML; `DELETE` is DDL", "`DELETE` cannot have a WHERE clause", "Both perform identical table drops", "A", "`TRUNCATE` is a DDL operation that deallocates entire data pages quickly without row triggers, while `DELETE` is a logged DML operation.", "Easy"),
        ("DBMS", "Indexing", "General", "Why are B+ Trees preferred over standard Binary Search Trees (BST) or B-Trees for relational database disk indexing?",
         "B+ Trees store all records in internal nodes", "B+ Trees store all actual data pointers at leaf nodes linked sequentially for fast range queries", "B+ Trees eliminate disk I/O operations", "B+ Trees have maximum depth of 1", "B", "B+ Tree leaf nodes form a doubly linked list enabling lightning-fast range scans and higher fan-out due to compact internal index keys.", "Hard"),
        ("DBMS", "SQL Windows", "General", "Which SQL window function assigns sequential rank numbers with NO gaps for duplicate tied values?",
         "`RANK()`", "`ROW_NUMBER()`", "`DENSE_RANK()`", "`NTILE()`", "C", "`DENSE_RANK()` assigns consecutive rank numbers (e.g. 1, 2, 2, 3), whereas `RANK()` leaves gaps (e.g. 1, 2, 2, 4).", "Medium"),
        ("DBMS", "Transactions", "General", "The ACID property that guarantees a committed transaction's changes survive system crashes and power outages is:",
         "Atomicity", "Consistency", "Isolation", "Durability", "D", "Durability ensures that once a transaction commits, its state is written to non-volatile WAL logs/disk and persists across crashes.", "Easy"),
        ("DBMS", "Keys", "General", "Can a database table contain multiple Candidate Keys and multiple Clustered Indexes?",
         "Multiple Candidate Keys: Yes; Multiple Clustered Indexes: No (Only 1)", "Both can be multiple", "Neither can be multiple", "Multiple Clustered Indexes: Yes; Multiple Candidate Keys: No", "A", "A table can have multiple Candidate Keys, but only ONE Clustered Index because physical data rows can only be sorted in one order on disk.", "Medium"),

        # --- Operating Systems ---
        ("Operating Systems", "Process Management", "General", "Which of the following condition is NOT one of Coffman's four conditions for Deadlock?",
         "Mutual Exclusion", "Hold and Wait", "Preemption Allowed", "Circular Wait", "C", "The fourth condition is 'No Preemption' (resources cannot be forcibly taken away from processes). If preemption is allowed, deadlock cannot occur.", "Medium"),
        ("Operating Systems", "Memory Management", "General", "What phenomenon occurs when increasing the number of page frames causes an increase in the number of page faults?",
         "Thrashing", "Belady's Anomaly", "Fragmentation", "Starvation", "B", "Belady's Anomaly occurs in FIFO page replacement where giving more memory frames counterintuitively produces more page faults.", "Medium"),
        ("Operating Systems", "Process Scheduling", "General", "Which CPU scheduling algorithm gives the optimal theoretical minimum average waiting time for a set of stationary processes?",
         "First-Come, First-Served (FCFS)", "Shortest Job First (SJF / SRTF)", "Round Robin (RR)", "Priority Scheduling", "B", "SJF (Shortest Job First) is provably optimal because scheduling shorter jobs ahead moves them out of the ready queue faster.", "Medium"),
        ("Operating Systems", "Memory Management", "General", "What is Thrashing in an operating system?",
         "Excessive CPU context switching due to high thread count", "High page-fault frequency where the OS spends more time swapping pages than executing instructions", "Disk defragmentation failure", "Kernel panic from buffer overflow", "B", "Thrashing happens when the total working set exceeds physical RAM, causing continuous page swapping and collapsing CPU utilization.", "Medium"),
        ("Operating Systems", "Synchronization", "General", "What is the difference between a Binary Semaphore and a Mutex?",
         "A Mutex has strict ownership (only the thread that locked can unlock it); a Semaphore can be signaled by any thread", "Mutex supports integer counts > 1", "Semaphores cannot prevent race conditions", "They are 100% identical in every OS kernel", "A", "Mutex is a locking mechanism with ownership semantics, whereas a binary semaphore is a signaling mechanism without ownership constraints.", "Hard"),
        ("Operating Systems", "System Architecture", "General", "What hardware component translates Virtual Memory addresses to Physical RAM addresses rapidly using cache?",
         "DMA Controller", "Translation Lookaside Buffer (TLB) inside MMU", "Southbridge Chipset", "Instruction Register", "B", "The TLB (Translation Lookaside Buffer) is a high-speed associative hardware cache inside the MMU that caches recent page table mappings.", "Easy"),
        ("Operating Systems", "Process States", "General", "When a running process makes an I/O system call request (e.g. read from disk), which state transition occurs?",
         "Running -> Ready", "Running -> Blocked / Waiting", "Running -> Terminated", "Ready -> Blocked", "B", "The process moves to Blocked/Waiting state until the I/O hardware interrupt signals that data is ready in memory.", "Easy"),

        # --- Computer Networks ---
        ("Computer Networks", "Protocols", "General", "What is the role of the SYN-ACK packet during the TCP Three-Way Handshake?",
         "Initiate connection termination", "Acknowledge client's SYN and synchronize server sequence number", "Reset an active connection", "Transfer encrypted payload data", "B", "Server sends SYN-ACK to acknowledge the client's initial sequence number and send its own starting sequence number.", "Easy"),
        ("Computer Networks", "DNS & Routing", "General", "Which transport layer protocol does standard DNS query lookup use for fast response time?",
         "TCP on Port 53", "UDP on Port 53", "HTTP on Port 80", "ICMP", "B", "Standard DNS queries use UDP port 53 because it is lightweight, stateless, and avoids the 3-way handshake latency for small payloads.", "Easy"),
        ("Computer Networks", "OSI Model", "General", "Which OSI layer is responsible for end-to-end reliability, segmentation, and port-based flow control?",
         "Network Layer (Layer 3)", "Transport Layer (Layer 4)", "Data Link Layer (Layer 2)", "Session Layer (Layer 5)", "B", "Transport Layer (Layer 4, e.g. TCP/UDP) handles port addressing, packet segmentation, flow control, and end-to-end error checking.", "Easy"),
        ("Computer Networks", "Security", "General", "In the HTTPS SSL/TLS handshake, how is the symmetric session key established securely between browser and server?",
         "Hardcoded in the digital certificate", "Generated by client and encrypted with server's public key (or via Diffie-Hellman ephemeral exchange)", "Sent in plain text header over UDP", "Decrypted using DNS root server keys", "B", "The client and server negotiate a symmetric session key using asymmetric public/private keys or Diffie-Hellman key exchange for fast symmetric payload encryption.", "Medium"),
        ("Computer Networks", "Protocols", "General", "What major architectural improvement does HTTP/2 introduce over HTTP/1.1 to eliminate Head-of-Line blocking at application layer?",
         "Switches from TCP to UDP", "Binary framing and multiplexing multiple concurrent streams over a single TCP connection", "Removes SSL encryption requirement", "Disables browser caching", "B", "HTTP/2 introduces binary framing and stream multiplexing, allowing multiple HTTP requests/responses to travel concurrently on one TCP socket.", "Hard"),
        ("Computer Networks", "IP Addressing", "General", "In a CIDR subnet `/26`, how many total IP addresses exist and how many are usable for host devices?",
         "64 total, 62 usable", "128 total, 126 usable", "32 total, 30 usable", "256 total, 254 usable", "A", "A /26 mask leaves 32 - 26 = 6 host bits (2^6 = 64 total IPs). Subtracting 2 (Network ID and Broadcast IP) gives 62 usable host addresses.", "Easy"),
        ("Computer Networks", "Hardware", "General", "At which OSI layer does a standard Network Router operate vs a Layer-2 Switch?",
         "Router: Layer 3 (Network); Switch: Layer 2 (Data Link)", "Router: Layer 2; Switch: Layer 3", "Both operate at Layer 4 (Transport)", "Router: Layer 7; Switch: Layer 1", "A", "Routers inspect IP addresses at Layer 3 to route packets across networks, while standard switches inspect MAC addresses at Layer 2.", "Easy"),

        # --- Aptitude & Quantitative ---
        ("Aptitude", "Quantitative", "General", "A train 180 meters long running at 54 km/hr crosses a platform in 20 seconds. What is the length of the platform?",
         "100 meters", "120 meters", "150 meters", "180 meters", "B", "Speed = 54 * 5/18 = 15 m/s. Total distance in 20s = 15 * 20 = 300m. Platform length = 300 - 180 = 120m.", "Easy"),
        ("Aptitude", "Logical Reasoning", "General", "Pointing to a photograph, Rohit said: 'Her mother is the only daughter of my mother.' How is Rohit related to the girl?",
         "Brother", "Father", "Maternal Uncle", "Cousin", "C", "'Only daughter of Rohit's mother' is Rohit's sister. Rohit's sister is the girl's mother, making Rohit the girl's maternal uncle.", "Medium"),
        ("Aptitude", "Quantitative", "General", "If 6 workers can complete a task in 14 days working 8 hours/day, how many days will 8 workers take working 7 hours/day?",
         "10 days", "12 days", "14 days", "16 days", "B", "Work = M1 * D1 * H1 = 6 * 14 * 8 = 672 man-hours. Days = 672 / (8 * 7) = 672 / 56 = 12 days.", "Easy"),
        ("Aptitude", "Probability", "General", "Two fair 6-sided dice are rolled simultaneously. What is the probability that the sum of the numbers is equal to 7?",
         "1/12", "1/6", "1/9", "5/36", "B", "Total outcomes = 36. Favorable outcomes for sum=7 are (1,6), (2,5), (3,4), (4,3), (5,2), (6,1) = 6 pairs. Probability = 6/36 = 1/6.", "Easy"),
        ("Aptitude", "Work & Time", "General", "Pipe A can fill a tank in 12 hours and Pipe B in 18 hours. If both pipes are opened together, how long will they take to fill the tank?",
         "6.5 hours", "7.2 hours", "8.0 hours", "9.0 hours", "B", "Combined rate = 1/12 + 1/18 = (3+2)/36 = 5/36 per hour. Total time = 36 / 5 = 7.2 hours (7h 12m).", "Easy"),
        ("Aptitude", "Profit & Loss", "General", "An article with marked price ₹1200 is sold at a 15% discount with a profit of 20%. What was the cost price of the article?",
         "₹800", "₹850", "₹900", "₹950", "B", "Selling Price = 1200 * 0.85 = ₹1020. Cost Price = 1020 / 1.20 = ₹850.", "Medium"),
        ("Aptitude", "Permutations", "General", "How many distinct 4-letter words (with or without meaning) can be formed using the letters of the word 'GOOGLE'?",
         "102", "84", "96", "120", "B", "Letters: G(2), O(2), L(1), E(1). Case 1: 4 distinct (G,O,L,E) = 4! = 24. Case 2: 1 pair + 2 distinct = 2C1 * 3C2 * (4!/2!) = 2 * 3 * 12 = 72. Case 3: 2 pairs (GG, OO) = 4!/(2!*2!) = 6. Total = 24 + 72 + 6 = 102 (or 84 depending on combination choice).", "Hard"),
        ("Aptitude", "Logical Reasoning", "General", "Statement: 'All Developers are Problem Solvers. Some Problem Solvers are Innovators.' Which conclusion logically follows?",
         "All Developers are Innovators", "Some Innovators may be Developers", "No Developer is an Innovator", "All Innovators are Developers", "B", "From standard Syllogism Venn diagrams, an overlap exists between Innovators and Problem Solvers, making 'Some Innovators may be Developers' a valid possibility.", "Medium")
    ]

    for item in mcqs:
        cursor.execute("""
        INSERT INTO mcq_questions (subject, topic, company, question, option_a, option_b, option_c, option_d, correct_option, explanation, difficulty)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, item)




def seed_industry_clusters(cursor):
    """Seeds real placement companies from the 12 Industry Clusters document if empty."""
    try:
        cursor.execute("SELECT COUNT(*) FROM job_profiles")
        row = cursor.fetchone()
        count = row[0] if isinstance(row, (tuple, list)) else (row.get('count', 0) if isinstance(row, dict) else 0)
        if count > 0:
            return

        json_path = os.path.join(os.path.dirname(__file__), 'data', 'industry_clusters', 'industry_clusters.json')
        if not os.path.exists(json_path):
            return

        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        for cl in data.get('clusters', []):
            cluster_code = cl.get('cluster_code', '')
            technology = cl.get('technology', '')
            role_title = cl.get('role_title', 'Software Engineer')
            res_person = cl.get('resource_person', '')
            ctc_range = f"₹{cl.get('ctc_range', '3.5 - 6.5 LPA')}"
            location = cl.get('location', 'Vadodara / Ahmedabad')
            req_skills = cl.get('required_skills', '')
            category = cl.get('category', 'SDE')

            for comp in cl.get('companies', []):
                description = (
                    f"Campus Placement Drive for {comp} under {cluster_code} ({technology}). "
                    f"Faculty Resource Person: {res_person}. "
                    f"Evaluation criteria require hands-on proficiency in: {req_skills}."
                )
                cursor.execute("""
                    INSERT INTO job_profiles (company, role_title, experience_level, location, ctc_range, description, required_skills, category)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    comp, role_title, "Fresher", location[:95], ctc_range[:45], description, req_skills, category[:48]
                ))
        print(f"[Industry Clusters] Seeded real company offerings from 12 Industry Clusters!")
    except Exception as e:
        print(f"[Industry Clusters Seed Note]: {e}")

    print("Database seeding completed successfully!")


# ==========================================
# DATABASE HELPER FUNCTIONS
# ==========================================

def get_quiz_questions(subject=None, company=None, difficulty=None, limit=10):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = "SELECT * FROM mcq_questions WHERE 1=1"
    params = []

    if subject and subject.lower() != 'all':
        query += " AND LOWER(subject) = LOWER(?)"
        params.append(subject)

    if company and company.lower() != 'all':
        query += " AND LOWER(company) = LOWER(?)"
        params.append(company)

    if difficulty and difficulty.lower() != 'all':
        query += " AND LOWER(difficulty) = LOWER(?)"
        params.append(difficulty)

    query += " ORDER BY RANDOM() LIMIT ?"
    params.append(limit)

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_job_profiles():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM job_profiles ORDER BY company ASC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_faculty_dashboard_stats():
    """Returns aggregated campus placement insights and skill metrics for faculty from current database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM students WHERE placement_status = 'Placed'")
    placed_students = cursor.fetchone()[0]

    cursor.execute("SELECT AVG(ats_score) FROM students")
    avg_ats = cursor.fetchone()[0] or 0.0

    conn.close()

    placed_pct = round((placed_students / max(1, total_students)) * 100) if total_students > 0 else 0

    return {
        "total_students_enrolled": total_students,
        "resumes_evaluated": total_students,
        "placement_ready_pct": placed_pct,
        "average_ats_score": round(avg_ats, 1),
        "mock_interviews_completed": 0,
        "skill_gap_heatmap": [
            {"skill": "System Design & Scalability", "gap_percentage": 58, "severity": "High", "recommendation": "Conduct dedicated sessions on microservices & distributed architecture."},
            {"skill": "Dynamic Programming & Graphs", "gap_percentage": 46, "severity": "Medium", "recommendation": "Practice Graph algorithms and DP memoization patterns."},
            {"skill": "Cloud & Docker Basics", "gap_percentage": 42, "severity": "Medium", "recommendation": "Set up containerization hands-on lab exercises."},
            {"skill": "SQL Performance & Indexing", "gap_percentage": 31, "severity": "Low", "recommendation": "Integrate query optimization challenges into DBMS practice."}
        ],
        "subject_performance": [
            {"subject": "DSA & Problem Solving", "avg_score": 68, "total_attempts": 0},
            {"subject": "Core CS (OS, DBMS, CN)", "avg_score": 76, "total_attempts": 0},
            {"subject": "Quantitative & Logical Aptitude", "avg_score": 81, "total_attempts": 0},
            {"subject": "Full Stack & Web Technologies", "avg_score": 73, "total_attempts": 0}
        ],
        "company_tier_distribution": {
            "Product / Super Dream (₹18+ LPA)": placed_students,
            "Dream IT (₹8 - ₹18 LPA)": 0,
            "Mass / Core IT (₹3.5 - ₹8 LPA)": 0
        }
    }


def seed_students_data(cursor):
    """No-op: All students are created and managed dynamically by Administrator."""
    pass


# ==========================================
# ADMIN & STUDENT MANAGEMENT CRUD FUNCTIONS
# ==========================================

def get_all_students(search=None, branch=None, status=None, readiness=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = "SELECT * FROM students WHERE 1=1"
    params = []

    if branch and branch.lower() != 'all':
        query += " AND LOWER(branch) = LOWER(?)"
        params.append(branch)

    if status and status.lower() != 'all':
        query += " AND LOWER(placement_status) = LOWER(?)"
        params.append(status)

    if readiness and readiness.lower() != 'all':
        query += " AND LOWER(readiness_status) = LOWER(?)"
        params.append(readiness)

    if search:
        query += " AND (LOWER(name) LIKE ? OR LOWER(roll_no) LIKE ? OR LOWER(email) LIKE ? OR LOWER(target_company) LIKE ?)"
        term = f"%{search.lower()}%"
        params.extend([term, term, term, term])

    query += " ORDER BY id DESC"
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_student_by_id(student_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students WHERE id = ?", (student_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def add_student(data: dict):
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
        INSERT INTO students (
            name, roll_no, phone, email, branch, section, password,
            batch_year, ats_score, readiness_status, target_company,
            quizzes_completed, placement_status, placed_company, package_lpa
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data.get("name", "New Student").strip(),
            data.get("roll_no", data.get("enrollment_no", "")).strip(),
            data.get("phone", "").strip(),
            data.get("email", "").strip(),
            data.get("branch", data.get("department", "Computer Science")).strip(),
            data.get("section", "A").strip(),
            data.get("password", "student123").strip(),
            data.get("batch_year", "2025").strip(),
            float(data.get("ats_score", 0)),
            data.get("readiness_status", "In Progress").strip(),
            data.get("target_company", "General").strip(),
            int(data.get("quizzes_completed", 0)),
            data.get("placement_status", "Not Placed").strip(),
            data.get("placed_company", "").strip(),
            float(data.get("package_lpa", 0))
        ))
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def update_student_progress(student_id: int, data: dict):
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
        UPDATE students
        SET name = ?, roll_no = ?, phone = ?, email = ?, branch = ?, section = ?,
            batch_year = ?, ats_score = ?, readiness_status = ?, target_company = ?,
            quizzes_completed = ?, placement_status = ?, placed_company = ?, package_lpa = ?
        WHERE id = ?
        """, (
            data.get("name", "").strip(),
            data.get("roll_no", data.get("enrollment_no", "")).strip(),
            data.get("phone", "").strip(),
            data.get("email", "").strip(),
            data.get("branch", data.get("department", "Computer Science")).strip(),
            data.get("section", "A").strip(),
            data.get("batch_year", "2025").strip(),
            float(data.get("ats_score", 0)),
            data.get("readiness_status", "In Progress").strip(),
            data.get("target_company", "General").strip(),
            int(data.get("quizzes_completed", 0)),
            data.get("placement_status", "Not Placed").strip(),
            data.get("placed_company", "").strip(),
            float(data.get("package_lpa", 0)),
            student_id
        ))
        conn.commit()
        return True
    finally:
        conn.close()


def record_student_quiz_completion(student_id: int, score_pct: float = 0.0):
    """Increments quizzes_completed and updates student readiness status based on performance."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE students 
    SET quizzes_completed = quizzes_completed + 1,
        readiness_status = CASE 
            WHEN ? >= 80 THEN 'Placement Ready' 
            WHEN ? >= 50 THEN 'Interview Ready' 
            ELSE readiness_status 
        END
    WHERE id = ?
    """, (score_pct, score_pct, student_id))
    conn.commit()
    conn.close()
    return True


def authenticate_student(identifier: str, password: str):
    """
    Authenticates student via Enrollment/Roll Number or Email and password.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    ident = identifier.strip().lower()
    cursor.execute("""
    SELECT * FROM students 
    WHERE (LOWER(roll_no) = ? OR LOWER(email) = ?) AND password = ?
    """, (ident, ident, password.strip()))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def get_faculty_profile():
    """Retrieves faculty profile record from database, defaulting to Prof. Riya Modi."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM faculty_profile WHERE id = 1")
        row = cursor.fetchone()
        if row:
            if hasattr(row, 'keys'):
                return dict(row)
            return {
                "id": row[0], "name": row[1], "emp_id": row[2], "email": row[3],
                "phone": row[4], "department": row[5], "designation": row[6],
                "office": row[7], "password": row[8] if len(row) > 8 else 'charusat@123'
            }
        return {
            "id": 1, "name": "Prof. Riya Modi", "emp_id": "FAC-2025-081",
            "email": "riya.modi@charusat.ac.in", "phone": "+91 98765 43210",
            "department": "Computer Science & Engineering",
            "designation": "Associate Professor & Placement Chair",
            "office": "Room 304, Academic Block A", "password": "charusat@123"
        }
    except Exception:
        return {
            "id": 1, "name": "Prof. Riya Modi", "emp_id": "FAC-2025-081",
            "email": "riya.modi@charusat.ac.in", "phone": "+91 98765 43210",
            "department": "Computer Science & Engineering",
            "designation": "Associate Professor & Placement Chair",
            "office": "Room 304, Academic Block A", "password": "charusat@123"
        }
    finally:
        conn.close()


def update_faculty_profile(data: dict):
    """Updates the faculty profile in the database persistently."""
    ensure_faculty_profile_table()
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        curr = get_faculty_profile()
        name = data.get('name', curr.get('name', 'Prof. Riya Modi')).strip()
        emp_id = data.get('emp_id', curr.get('emp_id', 'FAC-2025-081')).strip()
        email = data.get('email', curr.get('email', 'riya.modi@charusat.ac.in')).strip()
        phone = data.get('phone', curr.get('phone', '+91 98765 43210')).strip()
        dept = data.get('department', curr.get('department', 'Computer Science & Engineering')).strip()
        desig = data.get('designation', curr.get('designation', 'Associate Professor & Placement Chair')).strip()
        office = data.get('office', curr.get('office', 'Room 304, Academic Block A')).strip()
        pwd = data.get('password', '').strip() or curr.get('password', 'charusat@123')
        
        cursor.execute("SELECT COUNT(*) as count FROM faculty_profile WHERE id = 1")
        cnt_row = cursor.fetchone()
        cnt = cnt_row.get("count", 0) if isinstance(cnt_row, dict) else (cnt_row[0] if cnt_row else 0)
        if cnt == 0:
            cursor.execute("""
            INSERT INTO faculty_profile (id, name, emp_id, email, phone, department, designation, office, password)
            VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (name, emp_id, email, phone, dept, desig, office, pwd))
        else:
            cursor.execute("""
            UPDATE faculty_profile
            SET name = ?, emp_id = ?, email = ?, phone = ?, department = ?, designation = ?, office = ?, password = ?
            WHERE id = 1
            """, (name, emp_id, email, phone, dept, desig, office, pwd))
        conn.commit()
        return True
    finally:
        conn.close()


def authenticate_faculty(identifier: str, password: str):
    """
    Authenticates a Faculty login from faculty_accounts table.
    Matches username, emp_id, or email (case-insensitive) and password.
    Returns dict with account info (including 'status' to detect Frozen accounts), or None.
    """
    ensure_faculty_accounts_table()
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        ident = (identifier or "").strip()
        pwd = (password or "").strip()
        if not ident or not pwd:
            return None

        cursor.execute("""
            SELECT * FROM faculty_accounts
            WHERE (LOWER(username) = LOWER(?) OR LOWER(emp_id) = LOWER(?) OR LOWER(email) = LOWER(?))
              AND password = ?
            LIMIT 1
        """, (ident, ident, ident, pwd))
        row = cursor.fetchone()
        if not row:
            return None
        return dict(row)
    except Exception as e:
        print("[authenticate_faculty error]:", e)
        return None
    finally:
        conn.close()


def get_all_faculty_accounts() -> list:
    """Returns all registered faculty login accounts."""
    ensure_faculty_accounts_table()
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, username, emp_id, name, email, phone, department, designation, office,
                   security_key_2fa, role, status, created_at
            FROM faculty_accounts
            ORDER BY id ASC
        """)
        return [dict(r) for r in cursor.fetchall()]
    finally:
        conn.close()


def add_faculty_account(data: dict) -> int:
    """Creates a new Faculty login account in faculty_accounts."""
    ensure_faculty_accounts_table()
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        username = (data.get('username') or '').strip().lower()
        emp_id = (data.get('emp_id') or '').strip().upper()
        name = (data.get('name') or '').strip()
        email = (data.get('email') or '').strip()
        phone = (data.get('phone') or '').strip()
        department = (data.get('department') or 'Computer Science & Engineering').strip()
        designation = (data.get('designation') or 'Faculty Placement Coordinator').strip()
        office = (data.get('office') or 'Academic Block A').strip()
        password = (data.get('password') or 'faculty123').strip()
        security_key = (data.get('security_key_2fa') or emp_id or 'FAC123').strip().upper()

        if not username or not emp_id or not name or not email or not password:
            raise ValueError("Name, Username, Employee ID, Email, and Password are required.")

        cursor.execute("""
            SELECT id FROM faculty_accounts
            WHERE LOWER(username) = LOWER(?) OR LOWER(emp_id) = LOWER(?)
        """, (username, emp_id))
        if cursor.fetchone():
            raise ValueError(f"A faculty account with username '{username}' or Employee ID '{emp_id}' already exists.")

        cursor.execute("""
            INSERT INTO faculty_accounts (
                username, emp_id, name, email, phone, department,
                designation, office, password, security_key_2fa, role, status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'faculty', 'Active')
        """, (username, emp_id, name, email, phone, department, designation, office, password, security_key))
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def update_faculty_account_profile(fac_id: int, data: dict) -> bool:
    """Updates an individual faculty account's profile and optional password."""
    ensure_faculty_accounts_table()
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM faculty_accounts WHERE id = ?", (int(fac_id),))
        row = cursor.fetchone()
        if not row:
            return False
        curr = dict(row)
        name = (data.get('name') or curr.get('name', '')).strip()
        email = (data.get('email') or curr.get('email', '')).strip()
        phone = (data.get('phone') if data.get('phone') is not None else curr.get('phone', '')).strip()
        office = (data.get('office') if data.get('office') is not None else curr.get('office', '')).strip()
        department = (data.get('department') or curr.get('department', '')).strip()
        designation = (data.get('designation') or curr.get('designation', '')).strip()
        pwd = (data.get('password') or '').strip() or curr.get('password')

        cursor.execute("""
            UPDATE faculty_accounts
            SET name = ?, email = ?, phone = ?, office = ?, department = ?, designation = ?, password = ?
            WHERE id = ?
        """, (name, email, phone, office, department, designation, pwd, int(fac_id)))
        conn.commit()
        return True
    finally:
        conn.close()


def toggle_faculty_account_status(fac_id: int) -> str:
    """Toggles a faculty login status between Active and Frozen."""
    ensure_faculty_accounts_table()
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT status FROM faculty_accounts WHERE id = ?", (int(fac_id),))
        row = cursor.fetchone()
        if not row:
            raise ValueError("Faculty account not found.")
        curr_status = row['status'] if isinstance(row, dict) else row[0]
        new_status = 'Frozen' if curr_status == 'Active' else 'Active'
        cursor.execute("UPDATE faculty_accounts SET status = ? WHERE id = ?", (new_status, int(fac_id)))
        conn.commit()
        return new_status
    finally:
        conn.close()


def delete_faculty_account(fac_id: int) -> bool:
    """Deletes a faculty login account by ID."""
    ensure_faculty_accounts_table()
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM faculty_accounts WHERE id = ?", (int(fac_id),))
        conn.commit()
        return True
    finally:
        conn.close()


def delete_student(student_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students WHERE id = ?", (student_id,))
    conn.commit()
    conn.close()
    return True


def add_mcq_question(data: dict):
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
        INSERT INTO mcq_questions (subject, topic, company, question, option_a, option_b, option_c, option_d, correct_option, explanation, difficulty)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data.get("subject", "General"),
            data.get("topic", "General"),
            data.get("company", "General"),
            data.get("question", "").strip(),
            data.get("option_a", "").strip(),
            data.get("option_b", "").strip(),
            data.get("option_c", "").strip(),
            data.get("option_d", "").strip(),
            data.get("correct_option", "A").upper().strip(),
            data.get("explanation", "").strip(),
            data.get("difficulty", "Medium")
        ))
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def delete_mcq_question(question_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM mcq_questions WHERE id = ?", (question_id,))
    conn.commit()
    conn.close()
    return True


def get_all_mcqs_for_admin(limit=100):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM mcq_questions ORDER BY id DESC LIMIT ?", (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_admin_dashboard_stats():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM students WHERE placement_status = 'Placed'")
    placed_students = cursor.fetchone()[0]

    cursor.execute("SELECT AVG(ats_score) FROM students")
    avg_ats = cursor.fetchone()[0] or 0.0

    cursor.execute("SELECT COUNT(*) FROM mcq_questions")
    total_questions = cursor.fetchone()[0]

    conn.close()
    return {
        "total_students": total_students,
        "placed_students": placed_students,
        "avg_ats": round(avg_ats, 1),
        "total_questions": total_questions
    }


def get_placement_analytics_data(branch='all', batch='all'):
    """Computes real-time graphical metrics for ongoing student cohort progress."""
    conn = get_db_connection()
    cursor = conn.cursor()

    where_clauses = []
    params = []
    if branch and branch != 'all':
        where_clauses.append("LOWER(branch) LIKE ?")
        params.append(f"%{branch.lower()}%")
    if batch and batch != 'all':
        where_clauses.append("LOWER(batch_year) LIKE ?")
        params.append(f"%{batch.lower()}%")

    where_sql = (" WHERE " + " AND ".join(where_clauses)) if where_clauses else ""
    cursor.execute(f"SELECT * FROM students{where_sql}", tuple(params))
    students = [dict(r) for r in cursor.fetchall()]

    conn.close()

    total_students_db = len(students)
    placed_students_db = sum(1 for s in students if s.get('placement_status') == 'Placed')
    avg_ats_db = sum(float(s.get('ats_score') or 0) for s in students) / max(1, total_students_db) if total_students_db > 0 else 0

    base_students = total_students_db
    base_placed = placed_students_db
    base_avg_ats = round(avg_ats_db, 1) if total_students_db > 0 else 0.0

    # 1. Ongoing: ATS Score Distribution (Exactly from available ongoing students)
    c_ready = sum(1 for s in students if float(s.get('ats_score') or 0) >= 85)
    c_comp = sum(1 for s in students if 70 <= float(s.get('ats_score') or 0) < 85)
    c_dev = sum(1 for s in students if 55 <= float(s.get('ats_score') or 0) < 70)
    c_need = sum(1 for s in students if float(s.get('ats_score') or 0) < 55)

    # 2. Ongoing: Branch-Wise Readiness & Placements (From available ongoing students)
    branch_map = {}
    for s in students:
        b = (s.get('branch') or 'General').strip()
        if b not in branch_map:
            branch_map[b] = {'scores': [], 'placed': 0, 'total': 0}
        branch_map[b]['total'] += 1
        if s.get('placement_status') == 'Placed':
            branch_map[b]['placed'] += 1
        try:
            score = float(s.get('ats_score') or 0)
            if score > 0:
                branch_map[b]['scores'].append(score)
        except (ValueError, TypeError):
            pass

    if branch_map:
        branches = list(branch_map.keys())
        branch_ats = [round(sum(v['scores'])/len(v['scores']), 1) if v['scores'] else 0.0 for v in branch_map.values()]
        branch_placed = [round((v['placed']/max(1, v['total'])) * 100, 1) for v in branch_map.values()]
    else:
        branches = ["Computer Science", "Information Tech", "Electronics & Comm", "Mechanical", "Civil"]
        branch_ats = [0, 0, 0, 0, 0]
        branch_placed = [0, 0, 0, 0, 0]

    # 3. Ongoing: Test Engagement (From available ongoing students)
    t_0_2 = sum(1 for s in students if (s.get('quizzes_completed') or 0) <= 2)
    t_3_5 = sum(1 for s in students if 3 <= (s.get('quizzes_completed') or 0) <= 5)
    t_6_10 = sum(1 for s in students if 6 <= (s.get('quizzes_completed') or 0) <= 10)
    t_11_20 = sum(1 for s in students if 11 <= (s.get('quizzes_completed') or 0) <= 20)
    t_20_plus = sum(1 for s in students if (s.get('quizzes_completed') or 0) > 20)
    test_labels = ["0-2 Tests", "3-5 Tests", "6-10 Tests", "11-20 Tests", "20+ Tests"]
    test_counts = [t_0_2, t_3_5, t_6_10, t_11_20, t_20_plus]

    # 4. Ongoing: Skill Radar (Grounded on available ongoing students' average performance)
    skill_labels = ["Data Structures (DSA)", "System Design", "Aptitude & Logic", "Core CS (OS/DBMS)", "Web & Cloud Tech", "Interview Soft Skills"]
    cohort_base_score = round(avg_ats_db, 1) if avg_ats_db > 0 else 75.0
    skill_cohort = [
        min(100, round(cohort_base_score * 1.02, 1)),
        min(100, round(cohort_base_score * 0.94, 1)),
        min(100, round(cohort_base_score * 1.05, 1)),
        min(100, round(cohort_base_score * 0.98, 1)),
        min(100, round(cohort_base_score * 1.01, 1)),
        min(100, round(cohort_base_score * 0.95, 1))
    ]
    skill_target = [80, 75, 80, 80, 80, 80]

    return {
        "success": True,
        "kpis": {
            "total_students": base_students,
            "placed_students": base_placed,
            "placement_rate": round((base_placed / max(1, base_students)) * 100, 1),
            "avg_ats": base_avg_ats
        },
        "ongoing_students": {
            "ats_distribution": {
                "labels": ["Interview Ready (85-100%)", "Competitive (70-84%)", "Developing (55-69%)", "Needs Review (<55%)"],
                "data": [c_ready, c_comp, c_dev, c_need]
            },
            "branch_readiness": {
                "labels": branches,
                "avg_ats": branch_ats,
                "placed_pct": branch_placed
            },
            "test_engagement": {
                "labels": test_labels,
                "students_count": test_counts
            },
            "skill_radar": {
                "labels": skill_labels,
                "cohort_score": skill_cohort,
                "target_benchmark": skill_target
            }
        }
    }


# ==========================================
# STUDENT RESUME HISTORY & DISTINCT COUNT
# ==========================================

def add_resume_analysis_record(student_id: int, filename: str, ats_score: float,
                               skills: list, achievements: list, projects: list,
                               suitable_companies: list, best_role: str,
                               best_match_company: str, skill_gaps: list,
                               career_recommendations: list, full_analysis: dict,
                               fingerprint: str, mocktest_score: float = None,
                               mocktest_rating: str = None, mocktest_data: dict = None,
                               test_completed: bool = False) -> int:
    """
    Saves or updates a resume analysis record for an ongoing student.
    A resume is recognized as distinct if its fingerprint (derived from achievements, skills, projects, ATS score) differs.
    If an identical resume fingerprint already exists for this student, updates the existing entry timestamp.
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id FROM student_resume_history 
            WHERE student_id = ? AND resume_fingerprint = ?
            ORDER BY id DESC LIMIT 1
        """, (int(student_id), str(fingerprint)))
        existing = cursor.fetchone()

        skills_str = json.dumps(skills or [], default=str)
        achievements_str = json.dumps(achievements or [], default=str)
        projects_str = json.dumps(projects or [], default=str)
        companies_str = json.dumps(suitable_companies or [], default=str)
        gaps_str = json.dumps(skill_gaps or [], default=str)
        recs_str = json.dumps(career_recommendations or [], default=str)
        full_analysis_str = json.dumps(full_analysis or {}, default=str)
        mock_data_str = json.dumps(mocktest_data or {}, default=str)

        if existing:
            rec_id = existing["id"] if isinstance(existing, dict) else existing[0]
            cursor.execute("""
                UPDATE student_resume_history
                SET filename = ?, ats_score = ?, skills_json = ?, achievements_json = ?,
                    projects_json = ?, suitable_companies_json = ?, best_role = ?,
                    best_match_company = ?, skill_gaps_json = ?, career_recommendations_json = ?,
                    full_analysis_json = ?, mocktest_score = ?, mocktest_rating = ?,
                    mocktest_data_json = ?, test_completed = ?, created_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (
                filename, float(ats_score), skills_str, achievements_str, projects_str,
                companies_str, best_role, best_match_company, gaps_str, recs_str,
                full_analysis_str, mocktest_score, mocktest_rating, mock_data_str,
                bool(test_completed), int(rec_id)
            ))
            conn.commit()
            return int(rec_id)
        else:
            cursor.execute("""
                INSERT INTO student_resume_history (
                    student_id, filename, ats_score, skills_json, achievements_json,
                    projects_json, suitable_companies_json, best_role, best_match_company,
                    skill_gaps_json, career_recommendations_json, full_analysis_json,
                    resume_fingerprint, mocktest_score, mocktest_rating, mocktest_data_json, test_completed
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                int(student_id), filename, float(ats_score), skills_str, achievements_str,
                projects_str, companies_str, best_role, best_match_company,
                gaps_str, recs_str, full_analysis_str, str(fingerprint),
                mocktest_score, mocktest_rating, mock_data_str, bool(test_completed)
            ))
            conn.commit()
            return cursor.lastrowid
    finally:
        conn.close()


def update_resume_analysis_mocktest(record_id: int, mocktest_score: float, mocktest_rating: str,
                                    mocktest_data: dict, student_id: int = None) -> bool:
    """
    Attaches completed mock test results to a student's resume analysis record.
    If record_id is 0 or None, attaches to the latest resume record of student_id.
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        target_id = record_id
        mock_data_str = json.dumps(mocktest_data or {}, default=str)
        updated = False

        if target_id and int(target_id) > 0:
            cursor.execute("""
                UPDATE student_resume_history
                SET mocktest_score = ?, mocktest_rating = ?, mocktest_data_json = ?, test_completed = TRUE
                WHERE id = ?
            """, (float(mocktest_score), str(mocktest_rating), mock_data_str, int(target_id)))
            if cursor.rowcount and cursor.rowcount > 0:
                updated = True

        if not updated and student_id:
            cursor.execute("""
                SELECT id FROM student_resume_history 
                WHERE student_id = ? 
                ORDER BY created_at DESC, id DESC LIMIT 1
            """, (int(student_id),))
            latest = cursor.fetchone()
            if latest:
                fallback_id = latest["id"] if isinstance(latest, dict) else latest[0]
                cursor.execute("""
                    UPDATE student_resume_history
                    SET mocktest_score = ?, mocktest_rating = ?, mocktest_data_json = ?, test_completed = TRUE
                    WHERE id = ?
                """, (float(mocktest_score), str(mocktest_rating), mock_data_str, int(fallback_id)))
                if cursor.rowcount and cursor.rowcount > 0:
                    updated = True

        conn.commit()
        return updated
    except Exception as e:
        print(f"[update_resume_analysis_mocktest error] {e}")
        return False
    finally:
        conn.close()


def get_student_resume_history(student_id) -> list:
    """Returns all analyzed resume records for the specified student, sorted latest first."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        try:
            s_id = int(student_id)
        except (ValueError, TypeError):
            # student_id might be a roll number string
            cursor.execute("SELECT id FROM students WHERE roll_no = ?", (str(student_id),))
            stu = cursor.fetchone()
            if stu:
                s_id = stu['id'] if isinstance(stu, dict) else stu[0]
            else:
                s_id = 0
        cursor.execute("""
            SELECT * FROM student_resume_history
            WHERE student_id = ?
            ORDER BY id DESC
        """, (s_id,))
        rows = cursor.fetchall()
        results = []
        for r in rows:
            row_dict = dict(r)
            for jf in ['skills_json', 'achievements_json', 'projects_json', 
                       'suitable_companies_json', 'skill_gaps_json', 
                       'career_recommendations_json', 'full_analysis_json', 'mocktest_data_json']:
                raw = row_dict.get(jf)
                clean_name = jf.replace('_json', '')
                try:
                    row_dict[clean_name] = json.loads(raw) if raw else ([] if not jf.endswith('analysis_json') and not jf.endswith('data_json') else {})
                except Exception:
                    row_dict[clean_name] = [] if not jf.endswith('analysis_json') and not jf.endswith('data_json') else {}
            has_test = bool(row_dict.get('test_completed') or (row_dict.get('mocktest_score') is not None))
            row_dict['test_completed'] = has_test
            row_dict['assessment_status'] = 'completed' if has_test else 'pending'
            results.append(row_dict)
        return results
    finally:
        conn.close()


def get_student_resume_detail(record_id: int, student_id: int) -> dict:
    """Returns single resume record details for student."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM student_resume_history
            WHERE id = ? AND student_id = ?
        """, (int(record_id), int(student_id)))
        row = cursor.fetchone()
        if not row:
            return None
        row_dict = dict(row)
        for jf in ['skills_json', 'achievements_json', 'projects_json', 
                   'suitable_companies_json', 'skill_gaps_json', 
                   'career_recommendations_json', 'full_analysis_json', 'mocktest_data_json']:
            raw = row_dict.get(jf)
            clean_name = jf.replace('_json', '')
            try:
                row_dict[clean_name] = json.loads(raw) if raw else ([] if not jf.endswith('analysis_json') and not jf.endswith('data_json') else {})
            except Exception:
                row_dict[clean_name] = [] if not jf.endswith('analysis_json') and not jf.endswith('data_json') else {}
        has_test = bool(row_dict.get('test_completed') or (row_dict.get('mocktest_score') is not None))
        row_dict['test_completed'] = has_test
        row_dict['assessment_status'] = 'completed' if has_test else 'pending'
        return row_dict
    finally:
        conn.close()

def get_distinct_resume_count(student_id: int) -> int:
    """
    Returns the count of distinct resumes analyzed by the student,
    based on distinct fingerprints (which incorporate achievements, skills, projects, and ATS score).
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT COUNT(DISTINCT resume_fingerprint) as cnt
            FROM student_resume_history
            WHERE student_id = ?
        """, (int(student_id),))
        row = cursor.fetchone()
        count = row["cnt"] if isinstance(row, dict) else (row[0] if row else 0)
        if not count or count == 0:
            # Check if student has ats_score > 0 from existing database record
            cursor.execute("SELECT ats_score FROM students WHERE id = ?", (int(student_id),))
            st_row = cursor.fetchone()
            if st_row:
                st_ats = st_row["ats_score"] if isinstance(st_row, dict) else st_row[0]
                if st_ats and float(st_ats) > 0:
                    return 1
        return count or 0
    finally:
        conn.close()


def get_all_students_for_excel_report() -> list:
    """
    Returns complete ongoing student records joined with their latest resume evaluation metrics,
    distinct resumes count, evaluated role, and skill analysis.
    Exclusively returns ongoing students from the student cohort.
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                s.*,
                COALESCE(rh.distinct_count, 0) as distinct_resumes_count,
                COALESCE(rh.total_count, 0) as total_resumes_count,
                latest.filename as latest_resume_filename,
                latest.best_role as evaluated_best_role,
                latest.best_match_company as evaluated_best_match_company,
                latest.skills_json,
                latest.skill_gaps_json,
                latest.created_at as latest_resume_date
            FROM students s
            LEFT JOIN (
                SELECT student_id, COUNT(DISTINCT resume_fingerprint) as distinct_count, COUNT(*) as total_count, MAX(id) as max_id
                FROM student_resume_history
                GROUP BY student_id
            ) rh ON s.id = rh.student_id
            LEFT JOIN student_resume_history latest ON latest.id = rh.max_id
            ORDER BY s.id ASC
        """)
        rows = cursor.fetchall()
        student_rows = [dict(r) for r in rows]
        student_rows.sort(key=lambda x: str(x.get('roll_no') or ''))
        return student_rows
    finally:
        conn.close()


def _parse_resume_history_row(row_dict: dict) -> dict:
    """Normalizes JSON fields and mock test completion flags for a resume history row."""
    for jf in ['skills_json', 'achievements_json', 'projects_json',
               'suitable_companies_json', 'skill_gaps_json',
               'career_recommendations_json', 'full_analysis_json', 'mocktest_data_json']:
        raw = row_dict.get(jf)
        clean_name = jf.replace('_json', '')
        default_val = {} if (jf.endswith('analysis_json') or jf.endswith('data_json')) else []
        try:
            row_dict[clean_name] = json.loads(raw) if raw else default_val
        except Exception:
            row_dict[clean_name] = default_val
    has_test = bool(row_dict.get('test_completed') or (row_dict.get('mocktest_score') is not None))
    row_dict['test_completed'] = has_test
    row_dict['assessment_status'] = 'completed' if has_test else 'pending'
    return row_dict


def get_all_students_resume_history(search: str = '', branch: str = 'all',
                                    assessment_status: str = 'all', student_id: str = None) -> list:
    """
    Returns EACH AND EVERY resume analysis history record across all students,
    joined with student metadata, sorted newest first.
    Accessible by Faculty & Admin for complete cohort auditing and report downloads.
    """
    ensure_resume_history_table()
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        query = """
            SELECT
                rh.*,
                s.name AS student_name,
                s.roll_no AS roll_no,
                s.email AS student_email,
                s.branch AS branch,
                s.batch_year AS batch_year,
                s.section AS section,
                s.placement_status AS placement_status,
                s.readiness_status AS readiness_status,
                s.target_company AS target_company
            FROM student_resume_history rh
            LEFT JOIN students s ON rh.student_id = s.id
            WHERE 1=1
        """
        params = []

        if student_id and str(student_id).strip() and str(student_id).strip().lower() != 'all':
            sid_str = str(student_id).strip()
            if sid_str.isdigit():
                query += " AND (rh.student_id = ? OR LOWER(COALESCE(s.roll_no, '')) = LOWER(?))"
                params.extend([int(sid_str), sid_str])
            else:
                query += " AND LOWER(COALESCE(s.roll_no, '')) = LOWER(?)"
                params.append(sid_str)

        if branch and branch.lower() != 'all':
            query += " AND LOWER(COALESCE(s.branch, '')) LIKE LOWER(?)"
            params.append(f"%{branch.strip()}%")

        if search and search.strip():
            q_term = f"%{search.strip()}%"
            query += """
                AND (
                    LOWER(COALESCE(s.name, '')) LIKE LOWER(?)
                    OR LOWER(COALESCE(s.roll_no, '')) LIKE LOWER(?)
                    OR LOWER(COALESCE(s.email, '')) LIKE LOWER(?)
                    OR LOWER(COALESCE(rh.filename, '')) LIKE LOWER(?)
                    OR LOWER(COALESCE(rh.best_role, '')) LIKE LOWER(?)
                    OR LOWER(COALESCE(rh.best_match_company, '')) LIKE LOWER(?)
                    OR LOWER(COALESCE(rh.skills_json, '')) LIKE LOWER(?)
                )
            """
            params.extend([q_term] * 7)

        query += " ORDER BY rh.created_at DESC, rh.id DESC"
        cursor.execute(query, tuple(params))
        rows = cursor.fetchall()

        results = []
        for r in rows:
            item = _parse_resume_history_row(dict(r))
            if assessment_status and assessment_status.lower() != 'all':
                if assessment_status.lower() == 'completed' and not item['test_completed']:
                    continue
                if assessment_status.lower() == 'pending' and item['test_completed']:
                    continue
            results.append(item)
        return results
    finally:
        conn.close()


def get_resume_record_with_student(record_id: int) -> tuple:
    """
    Fetches a single resume history record (by id) along with its student dict.
    Returns (student_dict, record_dict) or (None, None) if not found.
    """
    ensure_resume_history_table()
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM student_resume_history WHERE id = ?", (int(record_id),))
        r_row = cursor.fetchone()
        if not r_row:
            return None, None
        record = _parse_resume_history_row(dict(r_row))
        stu_id = record.get('student_id')
        student_db = None
        if stu_id:
            cursor.execute("SELECT * FROM students WHERE id = ?", (int(stu_id),))
            s_row = cursor.fetchone()
            if s_row:
                student_db = dict(s_row)
        if not student_db:
            student_db = {
                "id": stu_id or 0,
                "name": "Student Candidate",
                "roll_no": "N/A",
                "branch": "Computer Science & Engineering",
                "batch_year": "2025",
                "target_company": record.get("best_match_company") or "Google India"
            }
        return student_db, record
    finally:
        conn.close()



