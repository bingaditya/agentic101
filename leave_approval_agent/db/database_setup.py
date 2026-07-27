import sqlite3
from pathlib import Path

# Create database in the same folder as this script
db_path = Path(__file__).parent / "leave_management.db"

def create_databases():
    """Create SQLite databases for leave management"""

    # Connect to database (creates if doesn't exist)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Drop existing tables (for fresh setup)
    cursor.execute("DROP TABLE IF EXISTS employees")
    cursor.execute("DROP TABLE IF EXISTS leave_balance")
    cursor.execute("DROP TABLE IF EXISTS team_calendar")
    cursor.execute("DROP TABLE IF EXISTS leave_policies")

    # TABLE 1: Employees
    cursor.execute("""
        CREATE TABLE employees (
            employee_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            department TEXT,
            manager TEXT
        )
    """)

    # TABLE 2: Leave Balance
    cursor.execute("""
        CREATE TABLE leave_balance (
            employee_id TEXT PRIMARY KEY,
            total_leaves INTEGER,
            used_leaves INTEGER,
            available_leaves INTEGER,
            FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
        )
    """)

    # TABLE 3: Team Calendar
    cursor.execute("""
        CREATE TABLE team_calendar (
            calendar_id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id TEXT,
            leave_date TEXT,
            leave_type TEXT,
            status TEXT,
            FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
        )
    """)

    # TABLE 4: Leave Policies
    cursor.execute("""
        CREATE TABLE leave_policies (
            policy_id INTEGER PRIMARY KEY AUTOINCREMENT,
            policy_name TEXT,
            max_days INTEGER,
            min_notice_days INTEGER,
            requires_approval BOOLEAN,
            sprint_sensitive BOOLEAN
        )
    """)

    # Insert sample data
    insert_sample_data(cursor)

    conn.commit()
    conn.close()

    print("✅ Databases created successfully!")
    print(f"   Location: {db_path}")


def insert_sample_data(cursor):
    """Insert sample data into databases"""

    # Insert Employees
    employees = [
        ("john.doe", "John Doe", "john.doe@company.com", "Engineering", "manager.john"),
        ("jane.smith", "Jane Smith", "jane.smith@company.com", "Engineering", "manager.john"),
        ("bob.wilson", "Bob Wilson", "bob.wilson@company.com", "HR", "manager.hr"),
    ]

    cursor.executemany(
        "INSERT INTO employees VALUES (?, ?, ?, ?, ?)",
        employees
    )

    # Insert Leave Balance
    balances = [
        ("john.doe", 20, 8, 12),
        ("jane.smith", 20, 15, 5),
        ("bob.wilson", 20, 5, 15),
    ]

    cursor.executemany(
        "INSERT INTO leave_balance VALUES (?, ?, ?, ?)",
        balances
    )

    # Insert Team Calendar (existing leaves)
    calendar = [
        (1, "john.doe", "2024-08-01", "sick_leave", "approved"),
        (2, "john.doe", "2024-08-02", "sick_leave", "approved"),
        (3, "jane.smith", "2024-08-05", "vacation", "approved"),
        (4, "jane.smith", "2024-08-06", "vacation", "approved"),
        (5, "jane.smith", "2024-08-07", "vacation", "approved"),
    ]

    cursor.executemany(
        "INSERT INTO team_calendar VALUES (?, ?, ?, ?, ?)",
        calendar
    )

    # Insert Leave Policies
    policies = [
        (1, "3-day leave", 3, 1, False, True),      # Auto-approve
        (2, "5-10 day leave", 10, 2, True, True),   # Needs approval
        (3, "Long leave", 30, 5, True, True),       # Needs manager approval
    ]

    cursor.executemany(
        "INSERT INTO leave_policies VALUES (?, ?, ?, ?, ?, ?)",
        policies
    )


if __name__ == "__main__":
    create_databases()
