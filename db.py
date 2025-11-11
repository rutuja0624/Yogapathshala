# db.py (REVISED for Mastery Path Logic)
import mysql.connector
import atexit
# Import the total pose count
from pose_data import TOTAL_POSES_AVAILABLE 

# Replace with your actual database credentials
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'yogapathshala'
}

# --- Database Connection Management (UNCHANGED) ---
db_conn = None
def get_db_connection():
    global db_conn
    if db_conn is None or not db_conn.is_connected():
        try:
            db_conn = mysql.connector.connect(**DB_CONFIG)
            return db_conn
        except mysql.connector.Error as err:
            print(f"Error connecting to MySQL: {err}")
            return None
    return db_conn

def close_db_connection(conn):
    if conn and conn.is_connected():
        conn.close()

# Register cleanup function
atexit.register(lambda: close_db_connection(db_conn))


# --- Progress Update Logic (NEW MASTERY LOGIC) ---
def update_progress(user_id, level, pose_name=None, session_completed=False):
    conn = get_db_connection()
    if conn is None:
        return

    cursor = conn.cursor()
    
    # ----------------------------------------------------
    # PART 1: RECORD POSE MASTERY (INSERT into pose_mastery)
    # ----------------------------------------------------
    if pose_name:
        try:
            # Insert the pose mastery. Uses UNIQUE KEY constraint on (user_id, pose_name)
            # ON DUPLICATE ensures no error if the user masters the same pose again.
            sql_mastery = """
                INSERT INTO pose_mastery (user_id, pose_name, level)
                VALUES (%s, %s, %s)
                ON DUPLICATE KEY UPDATE mastered_at = NOW();
            """
            cursor.execute(sql_mastery, (user_id, pose_name, level))
            conn.commit()
            print(f"Mastery recorded/confirmed for user {user_id}: {pose_name}")
        except mysql.connector.Error as err:
            print(f"Error recording pose mastery: {err}")
            conn.rollback()


    # ----------------------------------------------------
    # PART 2: RECALCULATE PROGRESS AND UPDATE PROGRESS TABLE
    # ----------------------------------------------------
    try:
        # A. Count the current unique mastered poses (This value is needed regardless of pose_name or session_completed)
        sql_count = "SELECT COUNT(*) FROM pose_mastery WHERE user_id = %s"
        cursor.execute(sql_count, (user_id,))
        mastered_count = cursor.fetchone()[0]
        
        # B. Calculate dynamic percentage
        total_available = TOTAL_POSES_AVAILABLE 
        
        # Calculate percentage as float (0.0 to 100.0)
        new_progress_percent = (mastered_count / total_available) * 100 if total_available > 0 else 0.0

        # C. Define sessions update (only if a full workout was completed)
        sessions_increment = 1 if session_completed else 0

        # D. Unified INSERT or UPDATE (Upsert logic on progress table)
        # Note: We must update the `level` column to reflect the last workout type the user completed.
        sql_upsert = """
            INSERT INTO progress (user_id, level, mastered_pose_count, sessions, progress_percent, status)
            VALUES (%s, %s, %s, %s, %s, 'active')
            ON DUPLICATE KEY UPDATE 
                sessions = sessions + %s,
                mastered_pose_count = %s,
                progress_percent = %s,
                level = %s;
        """
        # Note: We pass the full mastery count here, and only increment sessions.
        cursor.execute(sql_upsert, (
            user_id, level, mastered_count, sessions_increment, new_progress_percent,
            sessions_increment, mastered_count, new_progress_percent, level
        ))
        
        conn.commit()
        print(f"Progress updated for user {user_id}: Mastery={mastered_count}, Progress={new_progress_percent:.2f}%")

    except mysql.connector.Error as err:
        print(f"Error during progress recalculation: {err}")
        conn.rollback()
    finally:
        cursor.close()