# video_utils.py (FINAL CORRECTED AND STABLE VERSION)
import cv2
import numpy as np
import time
import os
import textwrap
import threading
import pyttsx3  # 🔊 Voice feedback (Keep installed locally)

# Import necessary components from other modules
from pose_data import POSE_DATA, mp_pose, mp_drawing
from db import update_progress

# ---------------------- Base Directory ----------------------
basedir = os.path.abspath(os.path.dirname(__file__))

# ---------------------- 🔊 Voice Feedback Setup ----------------------
# ---------------------- 🔊 Voice Feedback Setup ----------------------
engine = pyttsx3.init()
engine.setProperty("rate", 175)
engine.setProperty("volume", 1.0)

# Use only one time variable for the new continuous logic
last_voice_time = 0.0
MIN_INTERVAL_CONTINUOUS = 2.0 # seconds between repeated feedback

def speak_feedback(feedback):
    """
    Speaks feedback continuously if the pose is incorrect, based on time throttling.
    """
    global last_voice_time
    if not feedback:
        return
    
    # Extract the first line of text
    text = feedback[0] if isinstance(feedback, list) and feedback else str(feedback)
    now = time.time()
    
    # CRITICAL LOGIC: If interval has passed, speak the feedback.
    if (now - last_voice_time) >= MIN_INTERVAL_CONTINUOUS:
        last_voice_time = now
        # Call asynchronous speech thread
        threading.Thread(target=_speak_async, args=(text,), daemon=True).start()

def _speak_async(text):
    """Runs pyttsx3 in a separate thread to prevent blocking main loop."""
    try:
        engine.say(text)
        engine.runAndWait()
    except Exception:
        pass


# ---------------------- 🖼️ Multi-View Display (MINOR ADJUSTMENTS) ----------------------
def create_multi_view(frame, pose_name, level, feedback_list=None):
    feedback_list = feedback_list or []
    h, w, _ = frame.shape

    # Load pose image (simplified error handling)
    try:
        pose_image_path = os.path.join(
            basedir, 'static', 'poses',
            POSE_DATA[level]["poses"][
                next(i for i, pose in enumerate(POSE_DATA[level]["poses"]) if pose["name"] == pose_name)
            ]["image"]
        )
    except Exception:
        pose_image_path = None

    final_h = max(h, 720)
    final_w = int(final_h * 2.5)
    final_frame = np.full((final_h, final_w, 3), (200, 245, 200), dtype=np.uint8)

    # Pose reference image (left)
    pose_w = int(final_w * 0.3)
    pose_h = final_h
    pose_img = np.full((pose_h, pose_w, 3), (255, 255, 255), dtype=np.uint8)
    if pose_image_path and os.path.exists(pose_image_path):
        pose_img_raw = cv2.imread(pose_image_path)
        if pose_img_raw is not None:
            try:
                pose_img_resized = cv2.resize(pose_img_raw, (pose_w, pose_h))
                pose_img = pose_img_resized
            except Exception:
                pass
    final_frame[:, :pose_w] = pose_img

    # Webcam view (middle)
    webcam_w = int(final_w * 0.5)
    webcam_h = final_h
    aspect_ratio = frame.shape[1] / frame.shape[0]
    new_w = int(webcam_h * aspect_ratio)
    new_w = min(new_w, webcam_w)
    frame_resized = cv2.resize(frame, (new_w, webcam_h))
    x_offset = pose_w + (webcam_w - new_w) // 2
    final_frame[:, x_offset:x_offset + new_w] = frame_resized

    # Instruction panel (right)
    instr_w = final_w - pose_w - webcam_w
    instructions_frame = np.full((final_h, instr_w, 3), (180, 230, 180), dtype=np.uint8)
    cv2.putText(instructions_frame, pose_name, (20, 60),
                cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 100, 0), 3, cv2.LINE_AA)

    instructions_text = POSE_DATA[level]["instructions"].get(pose_name, ["No instructions found."])
    y_offset = 120
    for idx, line in enumerate(instructions_text, start=1):
        wrapped = textwrap.wrap(line, width=26)
        for j, subline in enumerate(wrapped):
            prefix = f"{idx}. " if j == 0 else "  "
            cv2.putText(instructions_frame, prefix + subline, (20, y_offset),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.65, (30, 50, 30), 2, cv2.LINE_AA)
            y_offset += 34

    # Real-time feedback
    y_offset += 40
    if feedback_list and not (len(feedback_list) == 1 and (
            "Perfect" in feedback_list[0] or "Workout finished!" in feedback_list[0])):
        cv2.putText(instructions_frame, "CORRECTIONS NEEDED:", (20, y_offset),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 180), 2, cv2.LINE_AA)
        y_offset += 34
        for line in feedback_list:
            wrapped = textwrap.wrap(line, width=26)
            for subline in wrapped:
                cv2.putText(instructions_frame, "-> " + subline,
                            (20, y_offset), cv2.FONT_HERSHEY_SIMPLEX,
                            0.6, (150, 0, 0), 2, cv2.LINE_AA)
                y_offset += 30
    elif feedback_list and "Perfect" in feedback_list[0]:
        cv2.putText(instructions_frame, "PERFECT ALIGNMENT!", (20, y_offset),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 150, 0), 2, cv2.LINE_AA)
        y_offset += 34
        cv2.putText(instructions_frame, feedback_list[0], (20, y_offset),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 100, 0), 2, cv2.LINE_AA)
    elif feedback_list and "Workout finished!" in feedback_list[0]:
        cv2.putText(instructions_frame, "WORKOUT COMPLETE!", (20, y_offset),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 150, 150), 2, cv2.LINE_AA)

    final_frame[:, pose_w + webcam_w:] = instructions_frame
    return final_frame


# ---------------------- 🎥 Pose Detection + Feedback ----------------------
USER_FEEDBACK = {}


def _async_update_progress(user_id, level, pose_name, session_completed):
    # Runs the database update on a separate thread
    try:
        update_progress(user_id, level, pose_name=pose_name, session_completed=session_completed)
    except Exception as e:
        print("[WARN] update_progress failed:", e)


def generate_frames(level, user_id):
    global USER_FEEDBACK
    if level not in POSE_DATA:
        yield b'Invalid level'
        return

    # --- CRITICAL CAMERA INITIALIZATION FIX ---
    cap = cv2.VideoCapture(0)
    
    # Try alternate indices if 0 fails, and set resolution regardless
    if not cap.isOpened():
        for idx in (1, 2, 3):
            cap = cv2.VideoCapture(idx)
            if cap.isOpened():
                break
    
    # Set standard resolution *after* opening to ensure Mediapipe gets clean input
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    if not cap.isOpened():
        yield b'Camera Error: Could not access webcam. Check if in use by another app.'
        return
    # --- END CRITICAL FIX ---


    pose_sequence = POSE_DATA[level]["poses"]
    pose_index = 0
    pose_start_time = None
    hold_time_required = 5
    workout_done = False
    feedback_list = []

    with mp_pose.Pose(
        static_image_mode=False,
        model_complexity=1,
        smooth_landmarks=True,
        enable_segmentation=False,
        min_detection_confidence=0.4, # Use 0.4 for better detection stability
        min_tracking_confidence=0.4
    ) as pose:

        while cap.isOpened() and not workout_done:
            success, frame = cap.read()
            if not success or frame is None:
                continue

            frame = cv2.flip(frame, 1) # Mirror the frame for intuitive use (optional)
            
            # Prepare image for Mediapipe
            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image.flags.writeable = False
            results = pose.process(image)
            image.flags.writeable = True
            frame = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

            # --- Pose Info ---
            pose_dict = pose_sequence[pose_index]
            target_name = pose_dict.get("name", "Unknown Pose")
            target_func = pose_dict.get("check_func") # Renamed from 'function' for clarity

            # Calculate session progress display (1/3, 2/3, etc.)
            total_poses_in_session = len(pose_sequence)
            poses_completed_count = pose_index
            session_progress_display = f"Session Progress: {poses_completed_count} / {total_poses_in_session} Poses"


            try:
                if results.pose_landmarks is None:
                    # No body detected in the frame
                    feedback_list = ["Adjust so your whole body is visible."]
                    # Speak feedback if necessary
                    speak_feedback(feedback_list) 
                else:
                    # --- POSE VALIDATION ---
                    landmarks = results.pose_landmarks.landmark
                    pose_correct, feedback_list = target_func(landmarks)
                    feedback_color = (0, 255, 0) if pose_correct else (0, 0, 255)

                    # Draw landmarks
                    mp_drawing.draw_landmarks(
                        frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS,
                        mp_drawing.DrawingSpec(color=feedback_color, thickness=2, circle_radius=2),
                        mp_drawing.DrawingSpec(color=feedback_color, thickness=2, circle_radius=2)
                    )

                    if pose_correct:
                        if pose_start_time is None:
                            pose_start_time = time.time()
                        elapsed = time.time() - pose_start_time
                        
                        # VISUAL FIX: Hold Time Text (Top Line)
                        cv2.putText(frame, f"Hold: {int(elapsed)}s / {hold_time_required}s", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 4)
                        cv2.putText(frame, f"Hold: {int(elapsed)}s / {hold_time_required}s", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, feedback_color, 2)
                        
                        # VISUAL FIX: Session Progress (Second Line)
                        cv2.putText(frame, session_progress_display, (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 3)
                        cv2.putText(frame, session_progress_display, (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)


                        if elapsed >= hold_time_required:
                            threading.Thread(target=_async_update_progress,
                                             args=(user_id, level, target_name, False),
                                             daemon=True).start()
                            speak_feedback("Pose complete!")
                            pose_index += 1
                            pose_start_time = None
                            if pose_index >= len(pose_sequence):
                                workout_done = True
                    else:
                        # Pose Incorrect - Show Corrections
                        pose_start_time = None
                        display_feedback = feedback_list if feedback_list else ["Adjusting posture..."]

                    # 🔊 Speak the current error (will repeat if time interval passes)
                        speak_feedback(display_feedback) 

                    # Store current feedback (for display)
                        if display_feedback:
                           USER_FEEDBACK[user_id] = display_feedback[0] if isinstance(display_feedback, list) else display_feedback
                        
                        # VISUAL FIX: Current Pose Goal (Top Line)
                        cv2.putText(frame, f"DO: {target_name}", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 4)
                        cv2.putText(frame, f"DO: {target_name}", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, feedback_color, 2)
                        
                        # VISUAL FIX: Session Progress (Second Line)
                        cv2.putText(frame, session_progress_display, (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 3)
                        cv2.putText(frame, session_progress_display, (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                        
                        # Speak feedback (rate limited)
                        speak_feedback(display_feedback)
                        
                        # Store feedback for external polling
                        USER_FEEDBACK[user_id] = display_feedback[0] if isinstance(display_feedback, list) else display_feedback

                        # VISUAL FIX: Correction Feedback (Third Line down)
                        font_scale = 0.7
                        y_fb = 120
                        
                        for line in (display_feedback if isinstance(display_feedback, list) else [display_feedback]):
                            wrapped = textwrap.wrap(line, width=50) 
                            for subline in wrapped:
                                cv2.putText(frame, subline, (20, y_fb), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 0, 0), 3) # Outline
                                cv2.putText(frame, subline, (20, y_fb), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (255, 255, 255), 2) # Fill
                                y_fb += 30

            except Exception as e:
                print(f"[ERROR] Exception during pose processing: {e}")
                pose_start_time = None
                feedback_list = ["Processing error; try again or reposition."]
                speak_feedback(feedback_list)
                
                # Visual fallback for error
                cv2.putText(frame, feedback_list[0], (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 4)
                cv2.putText(frame, feedback_list[0], (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 165, 255), 2)

            # Render multi-view frame
            try:
                current_pose_name = target_name if not workout_done else pose_sequence[-1]["name"]
            except Exception:
                current_pose_name = pose_sequence[0]["name"] # Fallback to first pose name

            final_frame = create_multi_view(frame, current_pose_name, level, feedback_list=feedback_list)
            ret, buffer = cv2.imencode('.jpg', final_frame)
            if ret:
                yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')

            # Workout finished (This break point is outside the try block, essential)
            if workout_done:
                threading.Thread(target=_async_update_progress,
                                 args=(user_id, level, None, True),
                                 daemon=True).start()
                speak_feedback(["Workout finished!"])
                break

    # Final frame loop after break
    if workout_done:
        for _ in range(50):
            last_pose_name = pose_sequence[-1]["name"] if pose_sequence else "Workout"
            final_frame = create_multi_view(frame, last_pose_name, level, feedback_list=["Workout finished!"])
            ret, buffer = cv2.imencode('.jpg', final_frame)
            if ret:
                yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')

    # Cleanup
    try:
        cap.release()
    except Exception:
        pass
    cv2.destroyAllWindows()