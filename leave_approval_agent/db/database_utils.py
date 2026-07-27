import sqlite3
from pathlib import Path
from typing import Dict, List, Optional

db_path = Path(__file__).parent / "leave_management.db"


def get_employee_leave_balance(employee_id: str) -> Dict:
    """Get leave balance for an employee"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT e.name, e.department, e.manager,
               l.total_leaves, l.used_leaves, l.available_leaves
        FROM employees e
        LEFT JOIN leave_balance l ON e.employee_id = l.employee_id
        WHERE e.employee_id = ?
    """, (employee_id,))

    result = cursor.fetchone()
    conn.close()

    if not result:
        return {"error": f"Employee {employee_id} not found"}

    return {
        "employee_id": employee_id,
        "name": result[0],
        "department": result[1],
        "manager": result[2],
        "total_leaves": result[3],
        "used_leaves": result[4],
        "available_leaves": result[5]
    }


def check_team_availability(start_date: str, end_date: str, exclude_employee: str = None) -> Dict:
    """Check team member availability during date range"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    query = """
        SELECT employee_id, COUNT(*) as leave_days
        FROM team_calendar
        WHERE leave_date BETWEEN ? AND ? AND status = 'approved'
    """

    params = [start_date, end_date]

    if exclude_employee:
        query += " AND employee_id != ?"
        params.append(exclude_employee)

    query += " GROUP BY employee_id"

    cursor.execute(query, params)
    results = cursor.fetchall()
    conn.close()

    team_availability = {
        "period": f"{start_date} to {end_date}",
        "unavailable_members": {}
    }

    for emp_id, leave_days in results:
        team_availability["unavailable_members"][emp_id] = leave_days

    return team_availability


def check_sprint_conflicts(start_date: str, end_date: str) -> Dict:
    """Check if leave overlaps with sprint dates"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # This is a simple check - in real scenario would have sprint table
    cursor.execute("""
        SELECT COUNT(*) as conflicts
        FROM team_calendar
        WHERE leave_date BETWEEN ? AND ?
    """, (start_date, end_date))

    conflicts = cursor.fetchone()[0]
    conn.close()

    return {
        "sprint_period": f"{start_date} to {end_date}",
        "team_members_on_leave": conflicts,
        "sprint_sensitive": conflicts > 2
    }


def get_leave_policy(days_requested: int) -> Dict:
    """Get applicable policy for requested leave days"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT policy_name, max_days, min_notice_days, requires_approval, sprint_sensitive
        FROM leave_policies
        WHERE max_days >= ?
        ORDER BY max_days ASC
        LIMIT 1
    """, (days_requested,))

    result = cursor.fetchone()
    conn.close()

    if not result:
        return {"error": "No policy found for requested days"}

    return {
        "policy_name": result[0],
        "max_days": result[1],
        "min_notice_days": result[2],
        "requires_approval": bool(result[3]),
        "sprint_sensitive": bool(result[4])
    }


def add_leave_request(employee_id: str, start_date: str, end_date: str, leave_type: str) -> Dict:
    """Add a leave request to the database"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO team_calendar (employee_id, leave_date, leave_type, status)
            VALUES (?, ?, ?, 'pending')
        """, (employee_id, start_date, leave_type))

        conn.commit()
        conn.close()

        return {"status": "success", "message": f"Leave request created for {employee_id}"}
    except Exception as e:
        conn.close()
        return {"status": "error", "message": str(e)}


def approve_leave_request(employee_id: str, start_date: str, approval_status: str) -> Dict:
    """Approve or reject a leave request"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("""
            UPDATE team_calendar
            SET status = ?
            WHERE employee_id = ? AND leave_date >= ?
        """, (approval_status, employee_id, start_date))

        conn.commit()

        # Update leave balance if approved
        if approval_status == "approved":
            cursor.execute("""
                UPDATE leave_balance
                SET used_leaves = used_leaves + 1,
                    available_leaves = available_leaves - 1
                WHERE employee_id = ?
            """, (employee_id,))
            conn.commit()

        conn.close()

        return {"status": "success", "message": f"Leave {approval_status} for {employee_id}"}
    except Exception as e:
        conn.close()
        return {"status": "error", "message": str(e)}


def get_all_employees() -> List[Dict]:
    """Get all employees"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT employee_id, name, department FROM employees")
    results = cursor.fetchall()
    conn.close()

    return [{"employee_id": r[0], "name": r[1], "department": r[2]} for r in results]
