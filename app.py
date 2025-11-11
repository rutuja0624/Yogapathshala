# app.py (FINAL VERIFIED)
from flask import Flask, render_template, Response, jsonify
import atexit

# Import necessary components
from db import get_db_connection, close_db_connection
from pose_data import POSE_DATA
from video_utils import generate_frames, USER_FEEDBACK # USER_FEEDBACK imported for potential external polling

app = Flask(__name__)
app.secret_key = 'yogapathshalasecretkey' # Added: Recommended for session security

# Register cleanup function (from db.py)
atexit.register(lambda: close_db_connection(get_db_connection())) 

# --- Flask Routes ---
@app.route('/')
def index():
    return "Please navigate to your dashboard to start the workout."

@app.route('/level/<level>')
def level_page(level):
    if level not in POSE_DATA:
        return "Invalid level", 404
    poses = POSE_DATA[level]["poses"]
    return render_template("level.html", level=level, poses=poses)

@app.route('/start_workout/<level>/<int:user_id>')
def start_workout(level, user_id):
    if level not in POSE_DATA:
        return "Invalid level", 404
    return render_template("workout.html", level=level, user_id=user_id)

@app.route('/video_feed/<level>/<int:user_id>')
def video_feed(level, user_id):
    # Calls the imported function from video_utils.py
    return Response(generate_frames(level, user_id), mimetype='multipart/x-mixed-replace; boundary=frame')

# --- Real-Time Feedback Endpoint (Optional, for potential future use) ---
@app.route("/feedback/<int:user_id>")
def feedback(user_id):
    # Retrieves the first line of feedback or returns an empty string
    feedback_list = USER_FEEDBACK.get(user_id, [""])
    feedback_text = feedback_list[0] if feedback_list and feedback_list[0] else ""
    return jsonify({"feedback": feedback_text})


@app.route("/test_db")
def test_db():
    conn = get_db_connection()
    if conn and conn.is_connected():
        cursor = conn.cursor()
        cursor.execute("SHOW TABLES;")
        tables = cursor.fetchall()
        cursor.close()
        return f"✅ Connected! Tables: {tables}"
    return "❌ DB connection failed"

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)