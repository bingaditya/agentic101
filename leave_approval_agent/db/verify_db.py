import sqlite3
from pathlib import Path

db_path = Path(__file__).parent / "leave_management.db"

def verify_database():
    """Verify database contents"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    print("\n" + "="*70)
    print("📊 DATABASE VERIFICATION")
    print("="*70)

    # Check employees
    print("\n👥 EMPLOYEES:")
    print("-" * 70)
    cursor.execute("SELECT * FROM employees")
    for row in cursor.fetchall():
        print(f"  {row[0]:15} | {row[1]:20} | {row[2]:30}")

    # Check leave balance
    print("\n📅 LEAVE BALANCE:")
    print("-" * 70)
    cursor.execute("""
        SELECT e.name, l.total_leaves, l.used_leaves, l.available_leaves
        FROM leave_balance l
        JOIN employees e ON l.employee_id = e.employee_id
    """)
    for row in cursor.fetchall():
        print(f"  {row[0]:20} | Total: {row[1]} | Used: {row[2]} | Available: {row[3]}")

    # Check team calendar
    print("\n📆 TEAM CALENDAR:")
    print("-" * 70)
    cursor.execute("""
        SELECT e.name, c.leave_date, c.leave_type, c.status
        FROM team_calendar c
        JOIN employees e ON c.employee_id = e.employee_id
    """)
    for row in cursor.fetchall():
        print(f"  {row[0]:20} | {row[1]} | {row[2]:15} | {row[3]}")

    # Check policies
    print("\n📋 LEAVE POLICIES:")
    print("-" * 70)
    cursor.execute("SELECT policy_name, max_days, min_notice_days, requires_approval FROM leave_policies")
    for row in cursor.fetchall():
        approval = "Yes" if row[3] else "No"
        print(f"  {row[0]:25} | Max: {row[1]} days | Notice: {row[2]} days | Approval: {approval}")

    conn.close()
    print("\n" + "="*70)
    print("✅ Database verified successfully!")
    print("="*70 + "\n")


if __name__ == "__main__":
    verify_database()
