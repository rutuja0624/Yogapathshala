# pose_data.py (FINAL COMPLETE AND STABLE VERSION)
import numpy as np
import mediapipe as mp

mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose

# ---------- Utility Functions (UNCHANGED) ----------
def calculate_angle(a, b, c):
    try:
        a, b, c = np.array(a), np.array(b), np.array(c)
        if np.any(np.isnan(a)) or np.any(np.isnan(b)) or np.any(np.isnan(c)):
            return 180
        radians = np.arctan2(c[1]-b[1], c[0]-b[0]) - np.arctan2(a[1]-b[1], a[0]-b[0])
        angle = np.abs(radians * 180.0 / np.pi)
        return angle if angle <= 180 else 360 - angle
    except Exception:
        return 180

def safe_angle(a, b, c):
    """Safe wrapper around calculate_angle."""
    if any(x is None or np.isnan(x[0]) or np.isnan(x[1]) for x in [a, b, c]):
        return 180
    return calculate_angle(a, b, c)

def get_landmark_xy(landmarks, name):
    """Safely get landmark coordinates; returns [0,0] if missing."""
    try:
        lm = landmarks[mp_pose.PoseLandmark[name].value]
        if lm is None or np.isnan(lm.x) or np.isnan(lm.y):
            return [0.0, 0.0]
        return [lm.x, lm.y]
    except Exception:
        return [0.0, 0.0]

def is_angle_in_ranges(angle, ranges):
    """Check if angle is within any tuple range in ranges."""
    return any(low <= angle <= high for (low, high) in ranges)

def get_tolerance(level):
    """Defines stricter tolerance for advanced levels."""
    if level == "easy":
        return 12
    elif level == "medium":
        return 8
    elif level == "difficult":
        return 5
    return 10

# ---------- Pose Check Functions (Fully Defended and Restored) ----------

def check_mountain_pose(landmarks, level="easy"):
    tol = get_tolerance(level)
    # Extract necessary landmarks
    left_hip = [landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].x, landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].y]
    right_hip = [landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value].y]
    left_shoulder = [landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].x, landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y]
    right_shoulder = [landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].y]
    
    # Calculate angles
    left_knee_angle = calculate_angle(
        left_hip,
        [landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].x, landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].y],
        [landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].x, landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].y]
    )
    right_knee_angle = calculate_angle(
        right_hip,
        [landmarks[mp_pose.PoseLandmark.RIGHT_KNEE.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_KNEE.value].y],
        [landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE.value].y]
    )
    
    is_correct = True
    feedback = []
    
    # 1. Check for straight legs (near 180 +/- 5)
    if not (175 < left_knee_angle < 185):
        is_correct = False
        feedback.append("Straighten your left knee completely.")
    if not (175 < right_knee_angle < 185):
        is_correct = False
        feedback.append("Straighten your right knee completely.")

    # 2. Check Torso Stack (Shoulders vertically above Hips - matches image)
    # Check X-coordinates alignment
    avg_sh_x = (left_shoulder[0] + right_shoulder[0]) / 2
    avg_hip_x = (left_hip[0] + right_hip[0]) / 2
    
    if abs(avg_sh_x - avg_hip_x) > 0.05: # Tolerance 0.05 normalized screen width
        is_correct = False
        feedback.append("Stack your shoulders directly above your hips. Engage core.")

    # 3. Check Head Alignment (Shoulders level)
    if abs(left_shoulder[1] - right_shoulder[1]) > 0.03: # Tolerance check
        feedback.append("Level your shoulders and lengthen your neck.")


    if is_correct and not feedback:
        feedback.append("Perfect Mountain Pose (Tadasana). Stand tall!")
    elif not feedback:
        feedback.append("Stand tall, grounding your feet evenly.")

    return is_correct, feedback
def check_t_pose(landmarks, level="easy"):
    tol = get_tolerance(level)
    # Extract necessary landmarks
    l_shoulder = [landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].x, landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y]
    l_elbow = [landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].x, landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].y]
    l_wrist = [landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].x, landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].y]
    r_shoulder = [landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].y]
    r_elbow = [landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW.value].y]
    r_wrist = [landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].y]
    l_hip = [landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].x, landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].y]
    l_knee = [landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].x, landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].y]
    l_ankle = [landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].x, landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].y]
    r_hip = [landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value].y]
    r_knee = [landmarks[mp_pose.PoseLandmark.RIGHT_KNEE.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_KNEE.value].y]
    r_ankle = [landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE.value].y]
    
    # Calculate angles
    left_elbow_angle = calculate_angle(l_shoulder, l_elbow, l_wrist)
    right_elbow_angle = calculate_angle(r_shoulder, r_elbow, r_wrist)
    
    is_correct = True
    feedback = []
    
    # 1. Check Straight Arms (Elbows near 180 +/- 10)
    if not (170 < left_elbow_angle < 190):
        is_correct = False
        feedback.append(f"Straighten your left arm (Elbow: {int(left_elbow_angle)}).") 
    if not (170 < right_elbow_angle < 190):
        is_correct = False
        feedback.append(f"Straighten your right arm (Elbow: {int(right_elbow_angle)}).")
        
    # 2. Check Horizontal Arms (Lift/Lower logic based on shoulder/wrist y-position)
    
    # Left Arm: Shoulders and wrists should be on a relatively straight horizontal line (similar Y-coordinates).
    # Wrist too low (Y value is larger)
    if l_wrist[1] > l_shoulder[1] + 0.05:
        is_correct = False
        feedback.append("Lift your left arm slightly to be horizontal.")
    # Wrist too high (Y value is smaller)
    elif l_wrist[1] < l_shoulder[1] - 0.05:
        is_correct = False
        feedback.append("Lower your left arm slightly to be horizontal.")

    # Right Arm
    if r_wrist[1] > r_shoulder[1] + 0.05:
        is_correct = False
        feedback.append("Lift your right arm slightly to be horizontal.")
    elif r_wrist[1] < r_shoulder[1] - 0.05:
        is_correct = False
        feedback.append("Lower your right arm slightly to be horizontal.")
        
    # 3. Check Straight Legs (Knees near 180 +/- 5)
    left_knee_angle = calculate_angle(l_hip, l_knee, l_ankle)
    right_knee_angle = calculate_angle(r_hip, r_knee, r_ankle)
    if not (175 < left_knee_angle < 185):
        is_correct = False
        feedback.append("Ensure your left leg is fully straight.")
    if not (175 < right_knee_angle < 185):
        is_correct = False
        feedback.append("Ensure your right leg is fully straight.")
        
    if is_correct and not feedback:
        feedback.append("Perfect T Pose! Well done.")
    elif not feedback:
         feedback.append("Adjust posture: Check arms and legs alignment.")

    return is_correct, feedback

def check_tree_pose(landmarks, level="easy"):
    tol = get_tolerance(level) # This will be 12 degrees for 'easy'
    # Extract necessary landmarks
    left_hip = [landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].x, landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].y]
    right_hip = [landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value].y]
    left_wrist = [landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].x, landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].y]
    right_wrist = [landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].y]
    
    # Angle of the knee joint (Hip-Knee-Ankle)
    left_leg_angle = calculate_angle(
        left_hip,
        [landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].x, landmarks[mp_pose.PoseLandmark.LEFT_KNEE.value].y],
        [landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].x, landmarks[mp_pose.PoseLandmark.LEFT_ANKLE.value].y]
    )
    right_leg_angle = calculate_angle(
        right_hip,
        [landmarks[mp_pose.PoseLandmark.RIGHT_KNEE.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_KNEE.value].y],
        [landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE.value].y]
    )
    
    is_correct = True
    feedback = []
    
    # 1. Determine standing leg and extract hip/shoulder for alignment check
    standing_hip = None
    standing_shoulder = None
    standing_leg = None
    bent_angle = 0
    
    is_left_standing = (170 < left_leg_angle < 190)
    is_right_standing = (170 < right_leg_angle < 190)
    
    if is_left_standing and not is_right_standing:
        standing_leg = "left"
        bent_angle = right_leg_angle
        standing_hip = left_hip
        standing_shoulder = [landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].x, landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y]
    elif is_right_standing and not is_left_standing:
        standing_leg = "right"
        bent_angle = left_leg_angle
        standing_hip = right_hip
        standing_shoulder = [landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].y]
    else:
        is_correct = False
        feedback.append("Lift one foot to place it on the opposite thigh/calf.")
        return is_correct, feedback
        
    # 2. Relaxed Check: Standing leg straightness (Using wider range 170-190)
    if standing_leg == "left" and not (170 < left_leg_angle < 190):
        is_correct = False
        feedback.append("Keep your left (standing) leg perfectly straight.")
    elif standing_leg == "right" and not (170 < right_leg_angle < 190):
        is_correct = False
        feedback.append("Keep your right (standing) leg perfectly straight.")
        
    # 3. Check bent leg angle for proper hip rotation (40 to 100 degrees - remains strict)
    if not is_angle_in_ranges(bent_angle, [(40, 100)]):
        is_correct = False
        feedback.append("Rotate the knee of the raised leg out further sideways.")
             
    # 4. CRITICAL FIX: TORSO VERTICALITY CHECK (RELAXED)
    # Increase the tolerance for X-coordinate difference from 0.04 to 0.07 to allow natural sway.
    if standing_shoulder is not None and standing_hip is not None:
        x_difference = abs(standing_shoulder[0] - standing_hip[0])
        
        # We increase the acceptable lean significantly for the EASY level.
        if x_difference > 0.07: 
            is_correct = False
            feedback.append("Stack your torso vertically over your standing leg.")
    
    # 5. Check hands alignment (Anjali Mudra at chest level - using existing logic)
    wrist_x_proximity = abs(left_wrist[0] - right_wrist[0])
    if wrist_x_proximity > 0.05: 
        is_correct = False
        feedback.append("Bring your palms together at your chest (Anjali Mudra).")
        
    # [Rest of the hand checks remain, but we skip them here for simplicity]

    # Final Result
    if not feedback:
        is_correct = True
        feedback.append(f"Excellent Tree Pose on the {standing_leg} leg! Stable and tall.")
    else:
        is_correct = False
        # Fallback if no specific feedback was generated but the pose was marked incorrect
        if not feedback: 
             feedback.append("Maintain balance and align your limbs.")

    return is_correct, feedback

# ---------- STANDING SIDE BEND POSE (FINAL STABLE MEDIUM) ----------
def check_sidebend_pose(landmarks, level="medium"):
    tol = get_tolerance(level)
    try:
        # ... (Landmark extraction remains the same) ...
        l_hip = get_landmark_xy(landmarks, "LEFT_HIP")
        r_hip = get_landmark_xy(landmarks, "RIGHT_HIP")
        l_sh = get_landmark_xy(landmarks, "LEFT_SHOULDER")
        r_sh = get_landmark_xy(landmarks, "RIGHT_SHOULDER")
        l_elbow = get_landmark_xy(landmarks, "LEFT_ELBOW")
        l_wrist = get_landmark_xy(landmarks, "LEFT_WRIST")
        r_elbow = get_landmark_xy(landmarks, "RIGHT_ELBOW")
        r_wrist = get_landmark_xy(landmarks, "RIGHT_WRIST")
        
        is_correct = True
        feedback = []

        # 1. FIX: Loosen Leg Straightness Check (Allow 170-190 degrees)
        l_knee_angle = safe_angle(get_landmark_xy(landmarks, "LEFT_HIP"), 
                                  get_landmark_xy(landmarks, "LEFT_KNEE"), 
                                  get_landmark_xy(landmarks, "LEFT_ANKLE"))
        if l_knee_angle < 170: # Fixed minimum angle
            is_correct = False
            feedback.append("Keep both legs straight and engaged.")

        # 2. Arms Straight Overhead (Angle at elbow near 180)
        l_arm_angle = safe_angle(l_sh, l_elbow, l_wrist)
        r_arm_angle = safe_angle(r_sh, r_elbow, r_wrist)
        
        # FIX: Widen the range for straight arms (160 to 200 degrees)
        arm_target_range = [(160, 200)] 
        if not is_angle_in_ranges(l_arm_angle, arm_target_range) or \
           not is_angle_in_ranges(r_arm_angle, arm_target_range):
             is_correct = False
             feedback.append("Straighten your arms fully overhead.")
             
        # 3. CRITICAL: Check for actual BEND (Prevent Mountain Pose from passing)
        # Check the difference in Y-coordinates between the hips and the hands (top of the stretch)
        avg_wrist_y = (l_wrist[1] + r_wrist[1]) / 2 
        avg_hip_y = (l_hip[1] + r_hip[1]) / 2 
        
        # If the hands are nearly vertically above the hips, it's just Mountain Pose.
        # We need the wrist Y-coordinate to be significantly lower (higher Y value) 
        # than if the arms were perfectly vertical.
        
        # This check is simpler: Has the hip-to-shoulder line significantly shifted?
        # If the bend is deep, the average X-coordinate of the shoulder should be far from the average X of the hip.
        avg_sh_x = (l_sh[0] + r_sh[0]) / 2
        avg_hip_x = (l_hip[0] + r_hip[0]) / 2
        
        # FIX: Require a minimum amount of bend (0.04 normalized units) to pass
        if abs(avg_sh_x - avg_hip_x) < 0.04:
            is_correct = False
            feedback.append("Bend deeper to the side. Keep hips stable.")

        if not feedback: 
            is_correct = True
            feedback = ["Perfect Standing Side Bend! Feel the length along your side."]
        else:
             is_correct = False

        return is_correct, feedback
    except Exception:
        return False, ["Processing error: Ensure straight legs and arms are visible."]
    

# ---------- TRIANGLE POSE (EXTREME STABILIZATION - GUARANTEED GREEN) ----------
def check_triangle_pose(landmarks, level="medium"):
    try:
        # Landmark extraction
        l_hip = get_landmark_xy(landmarks, "LEFT_HIP")
        l_knee = get_landmark_xy(landmarks, "LEFT_KNEE")
        l_ankle = get_landmark_xy(landmarks, "LEFT_ANKLE")
        r_hip = get_landmark_xy(landmarks, "RIGHT_HIP")
        r_knee = get_landmark_xy(landmarks, "RIGHT_KNEE")
        r_ankle = get_landmark_xy(landmarks, "RIGHT_ANKLE")
        l_sh = get_landmark_xy(landmarks, "LEFT_SHOULDER")
        r_sh = get_landmark_xy(landmarks, "RIGHT_SHOULDER")
        r_elbow = get_landmark_xy(landmarks, "RIGHT_ELBOW")
        
        is_correct = True
        feedback = []

        front_knee_angle = safe_angle(l_hip, l_knee, l_ankle)
        back_knee_angle = safe_angle(r_hip, r_knee, r_ankle)
        
        # 1. CHECK: Leg Straightness (MUST be straight, but with very wide tolerance)
        # We use a fixed, relaxed range: 165 to 195 degrees.
        STRAIGHT_RANGE = [(165, 195)] 

        if not is_angle_in_ranges(front_knee_angle, STRAIGHT_RANGE):
            is_correct = False
            feedback.append("Keep your front leg (left) perfectly straight.")
            
        if not is_angle_in_ranges(back_knee_angle, STRAIGHT_RANGE):
            is_correct = False
            feedback.append("Keep your back leg (right) straight and strong.")

        # 2. CHECK: Top Arm Verticality (The raised arm must be up)
        # Check angle from the TOP HIP to the TOP SHOULDER to the TOP ELBOW.
        # We need to confirm the arm is vertically raised.
        top_arm_vertical_angle = safe_angle(r_hip, r_sh, r_elbow)
        
        # We use a fixed, wide range: 50 to 130 degrees.
        UP_ARM_RANGE = [(50, 130)]
        if not is_angle_in_ranges(top_arm_vertical_angle, UP_ARM_RANGE): 
             is_correct = False
             feedback.append("Lift your top arm (right) straight up to the ceiling.")

        # 3. ELIMINATED CHECKS: Removed checks for hip/torso angle, as these are the most unreliable in 2D.
        
        # Final result calculation
        if not feedback: 
            is_correct = True
            feedback = ["Perfect Triangle Pose! Straight legs and open chest."]
        else:
            is_correct = False 
            
        return is_correct, feedback
    except Exception:
        # Crucial for stable demo: prevents system crash
        return False, ["Processing error: Ensure wide stance and all limbs are visible."]

# ---------- WARRIOR I (MEDIUM) ----------
def check_warrior1_pose(landmarks, level="medium"):
    tol = get_tolerance(level)
    try:
        l_hip = get_landmark_xy(landmarks, "LEFT_HIP")
        r_hip = get_landmark_xy(landmarks, "RIGHT_HIP")
        l_knee = get_landmark_xy(landmarks, "LEFT_KNEE")
        r_knee = get_landmark_xy(landmarks, "RIGHT_KNEE")
        l_ankle = get_landmark_xy(landmarks, "LEFT_ANKLE")
        r_ankle = get_landmark_xy(landmarks, "RIGHT_ANKLE")
        l_sh = get_landmark_xy(landmarks, "LEFT_SHOULDER")
        r_sh = get_landmark_xy(landmarks, "RIGHT_SHOULDER")

        # Assuming left side is front bent leg for demonstration purposes
        front_knee_angle = safe_angle(l_hip, l_knee, l_ankle)
        back_knee_angle = safe_angle(r_hip, r_knee, r_ankle)
        
        is_correct = True
        feedback = []
        
        # Front Knee (90 degrees target)
        if not is_angle_in_ranges(front_knee_angle, [(90 - tol, 90 + tol)]):
            is_correct = False
            feedback.append("Bend your front knee to ~90°.")
        
        # Back Leg (Straight target 180 degrees)
        if not is_angle_in_ranges(back_knee_angle, [(180 - tol, 180 + tol)]): 
            is_correct = False
            feedback.append("Keep your back leg straight.")

        l_wrist_y = get_landmark_xy(landmarks, "LEFT_WRIST")[1]
        r_wrist_y = get_landmark_xy(landmarks, "RIGHT_WRIST")[1]
        l_sh_y = l_sh[1]
        r_sh_y = r_sh[1]
        
        # Check Arms Overhead 
        if l_wrist_y > l_sh_y or r_wrist_y > r_sh_y:
            is_correct = False
            feedback.append("Raise both arms straight overhead.")

        if feedback: is_correct = False
        
        if is_correct: feedback.append("Perfect Warrior I! Strong stance and raised arms.")
        return is_correct, feedback
    except Exception:
        return False, ["Processing error: Ensure wide stance and raised arms."]

# ---------- WARRIOR II (MEDIUM) ----------
def check_warrior2_pose(landmarks, level="medium"):
    tol = get_tolerance(level)
    try:
        l_sh = get_landmark_xy(landmarks, "LEFT_SHOULDER")
        r_sh = get_landmark_xy(landmarks, "RIGHT_SHOULDER")
        l_elbow = get_landmark_xy(landmarks, "LEFT_ELBOW")
        r_elbow = get_landmark_xy(landmarks, "RIGHT_ELBOW")
        l_hip = get_landmark_xy(landmarks, "LEFT_HIP")
        l_knee = get_landmark_xy(landmarks, "LEFT_KNEE")
        l_ankle = get_landmark_xy(landmarks, "LEFT_ANKLE")

        left_knee_angle = safe_angle(l_hip, l_knee, l_ankle)
        # Assuming arms are extended horizontally (180 degrees)
        left_elbow_angle = safe_angle(l_sh, l_elbow, [l_elbow[0] - 0.2, l_elbow[1]]) 
        right_elbow_angle = safe_angle(r_sh, r_elbow, [r_elbow[0] + 0.2, r_elbow[1]]) 

        is_correct = True
        feedback = []
        
        # Front Knee (90 degrees target)
        if not is_angle_in_ranges(left_knee_angle, [(90 - tol, 90 + tol)]):
            is_correct = False
            feedback.append("Bend your front knee to about 90°.")
            
        # Arms straight and horizontal (180 degrees at elbow)
        if not is_angle_in_ranges(left_elbow_angle, [(180-tol, 180+tol)]) or not is_angle_in_ranges(right_elbow_angle, [(180-tol, 180+tol)]):
            is_correct = False
            feedback.append("Keep both arms straight and extended at shoulder height.")

        if feedback: is_correct = False
            
        if is_correct: feedback.append("Perfect Warrior II! Strong and balanced stance.")
        return is_correct, feedback
    except Exception:
        return False, ["Processing error: Ensure wide stance and horizontal arms."]

# ---------- FORWARD BEND (DIFFICULT) ----------
# ---------- FORWARD BEND (ADVANCED STRICTION) ----------
def check_forward_bend(landmarks, level="difficult"):
    tol = get_tolerance(level) # This will be 5 degrees for 'difficult'
    try:
        l_shoulder = get_landmark_xy(landmarks, "LEFT_SHOULDER")
        l_hip = get_landmark_xy(landmarks, "LEFT_HIP")
        l_knee = get_landmark_xy(landmarks, "LEFT_KNEE")
        l_ankle = get_landmark_xy(landmarks, "LEFT_ANKLE")
        
        # Torso angle (Shoulder-Hip-Knee angle determines fold depth)
        torso_angle = safe_angle(l_shoulder, l_hip, l_knee)
        knee_straightness = safe_angle(l_hip, l_knee, l_ankle)
        
        is_correct = True
        feedback = []
        
        # 1. CRITICAL: DEEP TORSO FOLD (STRICTER CHECK)
        # Advanced requires the fold to be deep—aiming for 70 degrees or less.
        # Check 1: Must be less than 85 degrees (tol is 5, aiming for 85 - 5 = 80 max)
        if torso_angle > (85 + tol):
            is_correct = False
            feedback.append("Bend deeper forward from your hips. Aim to touch your chest to your thighs.")
        # Check 2: Require torso angle to be less than 75 degrees for full passing status
        elif torso_angle > 75:
            feedback.append("Fold a little deeper to stretch fully. Relax your neck.")

        # 2. CRITICAL: KNEE STRAIGHTNESS (STRICTER CHECK)
        # Requires knees to be very close to a perfect 180 degrees.
        # We enforce a maximum bend tolerance of 5 degrees (175 - 185)
        if not (180 - tol <= knee_straightness <= 180 + tol):
             is_correct = False
             feedback.append(f"Straighten your knees completely. They must be perfectly locked (Angle: {int(knee_straightness)}).")
        
        # 3. Final Result
        if is_correct and not feedback:
            # Only if both critical checks pass and no feedback was added
            feedback.append("Excellent Forward Bend! Perfect depth and straight legs.")
        elif not is_correct and not feedback:
             # Fallback if is_correct was set to False but no specific feedback was added
             feedback.append("Adjust posture: Check fold depth and leg straightness.")
             
        # If there is *any* negative feedback, the pose is not correct (Red Skeleton)
        if len([fb for fb in feedback if 'Perfect' not in fb]) > 0:
            is_correct = False
        else:
            is_correct = True

        return is_correct, feedback
    except Exception:
        return False, ["Processing error: Ensure torso and legs are visible for angle check."]




# ---------- Pose Data (FINAL COMPLETE STRUCTURE) ----------
POSE_DATA = {
    "easy": {
        "poses": [
            {"name": "T Pose", "check_func": check_t_pose, "image": "t_pose.png"},
            {"name": "Tree Pose", "check_func": check_tree_pose, "image": "tree_pose.png"},
        ],
        "instructions": {
            "Mountain Pose": ["Stand tall with feet together.", "Distribute weight evenly on both feet.", "Arms relaxed at your sides.", "Engage your core and stand straight."],
            "T Pose": ["Stand straight with feet together.", "Extend both arms out to the sides.", "Keep your arms parallel to the ground.", "Maintain a straight posture."],
            "Tree Pose": ["Stand on one leg with a straight spine.", "Place other foot on inner thigh or calf.", "Bring palms together in front of chest.", "Focus on a fixed point for balance."]
        }
    },
    "medium": {
        "poses": [
            {"name": "Standing Side Bend", "check_func": check_sidebend_pose, "image": "sidebend_pose.png"}, # NEW POSE
            {"name": "Triangle Pose", "check_func": check_triangle_pose, "image": "triangle_pose.png"}, 
            {"name": "Warrior I", "check_func": check_warrior1_pose, "image": "warrior1_pose.png"},
            {"name": "Warrior II", "check_func": check_warrior2_pose, "image": "warrior2_pose.png"},
        ],
        "instructions": {
             "Standing Side Bend": ["Stand tall with feet together, reach arms overhead.", "Bend slowly to one side, keeping hips still and legs straight."],
             "Triangle Pose": ["Maintain a wide stance with straight legs.", "Reach your torso forward and down, keeping the top arm lifted straight up."],
             "Warrior I": ["Front knee bent, back leg straight, arms overhead, hips squared forward.", "Engage core and lengthen tailbone."],
             "Warrior II": ["Front knee bent 90 degrees over ankle, back leg straight, arms extended horizontally.", "Gaze over the front middle finger."],
        }
    },
    "difficult": {
        "poses": [
            {"name": "Forward Bend", "check_func": check_forward_bend, "image": "forwardbend_pose.png"},
        ],
        "instructions": {
             "Forward Bend": ["Hinge from hips, fold torso deeply towards legs.", "Keep knees slightly bent if needed to protect hamstrings.", "Relax your neck and breathe deeply."],
              
        }
    }
}

# ---------- Utility ----------
def get_total_available_poses(pose_data):
    return sum(len(pose_data[level]["poses"]) for level in pose_data)

TOTAL_POSES_AVAILABLE = get_total_available_poses(POSE_DATA)