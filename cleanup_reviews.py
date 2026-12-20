import sqlite3

DB_PATH = "storage/knowledgehub.db"

conn = sqlite3.connect(DB_PATH)

try:
    cursor = conn.cursor()

    cursor.execute("BEGIN IMMEDIATE")

    # 1. Delete ALL reviews
    cursor.execute("DELETE FROM reviews")
    print(f"Deleted {cursor.rowcount} reviews")

    # 2. Delete ALL audit history
    cursor.execute("DELETE FROM review_audit")
    print(f"Deleted {cursor.rowcount} audit records")

    # 3. Reset claim statuses
    cursor.execute("""
        UPDATE claims
        SET claim_status = 'registered'
        WHERE claim_id IN ('CLM-1001', 'CLM-1002')
    """)

    print(f"Reset {cursor.rowcount} claim statuses")

    conn.commit()

    print("Reviews, audit history and claim statuses reset successfully!")

except Exception:
    conn.rollback()
    raise

finally:
    conn.close()