# Yogapathshala
This is an AI Powered Yoga Pose Detection System.
# 🧘‍♀️ YogaPathshala – Yoga Posture Correction System

A computer vision–based **Yoga Posture Correction System** that uses a **Flask application** for real-time yoga guidance and a **PHP/MySQL backend** for user authentication and progress tracking through **Admin** and **Customer Dashboards**.

---

## 🌟 Overview

YogaPathshala integrates **AI-based body posture detection** using MediaPipe with a web dashboard for instructors and users.  
It helps users perform yoga poses correctly by giving real-time feedback and tracks their progress over time.

---

## 🛠️ Tools and Technologies Used

| Category | Tool/Technology | Role in Project |
| :--- | :--- | :--- |
| **Backend & Web Server** | **Flask (Python)** | Serves the web pages, handles video streaming, and integrates the computer vision logic. |
| **Database** | **MySQL** | Stores user accounts (`users`) and progress data (`progress`) for persistent tracking. |
| **Database Connector** | **mysql.connector (Python)** | Connects Flask to MySQL for CRUD operations. |
| **Computer Vision/AI** | **MediaPipe Pose** | Detects 33 body landmarks for high-fidelity yoga posture tracking. |
| **Video Processing** | **OpenCV (cv2)** & **NumPy** | Handles webcam input, image manipulation, drawing, and frame encoding for live feedback. |
| **Frontend/Dashboard** | **HTML, CSS, JavaScript, PHP** | PHP manages authentication & data fetching; HTML/CSS structure the dashboard; JS handles interactivity. |
| **Data Visualization** | **Chart.js** | Displays user progress and analytics through interactive charts on the admin panel. |

---

## 💻 Project Structure and Functionality

### 🧩 1. `app.py` – Flask Application (Real-time Yoga Tracker)
Handles:
- Real-time webcam capture and frame processing  
- Pose detection and angle calculation using MediaPipe + NumPy  
- Evaluation of yoga poses (T Pose, Tree Pose, Side Bend, etc.)  
- Real-time feedback and progress tracking  
- Integration with MySQL for updating user performance  

---

### 🧘 2. `customer_dashboard.php`
- User authentication and session management  
- Displays personalized progress data  
- Uses **Chart.js** to visualize “Sessions Completed vs Remaining”  
- Redirects to Flask routes to start workouts (`/start_workout/<level>/<user_id>`)

---

### 👩‍💼 3. `admin_dashboard.php`
- Admin login and role-based access  
- Aggregates data from `users` and `progress` tables  
- Displays stats (total users, average progress, session activity)  
- Generates JSON data for visualization via `admin_dashboard.js`

---

### 📊 4. `admin_dashboard.js`
Handles:
- Data filtering, searching, and sorting  
- Dynamic table rendering and progress visualization  
- Chart.js-based graphs:
  - Level Distribution (Pie)
  - Sessions per User (Bar)
  - User Status (Doughnut)
  - Engagement Heatmap (Bar)
- CSV export of user data

---

### 🎨 5. `admin_dashboard.css`
- Responsive, clean green-themed design  
- Card-based layout for statistics  
- Subtle shadows and highlights for a modern dashboard look  

---

## 🧠 Key Features

✅ Real-time yoga posture correction using computer vision  
✅ Flask-based backend with MySQL integration  
✅ Role-based dashboards (Admin & Customer)  
✅ Data visualization using Chart.js  
✅ Progress tracking and CSV data export  
✅ Cross-language architecture (Python + PHP integration)


