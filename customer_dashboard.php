<?php
session_start();
if (!isset($_SESSION['role']) || $_SESSION['role'] != 'customer') {
    header("Location: login.php");
    exit();
}

include 'db_connect.php';
$user_id = $_SESSION['user_id'];

// Fetch user info
$user_sql = "SELECT * FROM users WHERE id=$user_id";
$user_result = $conn->query($user_sql);
$user = $user_result->fetch_assoc();

// Fetch progress info
$sql = "SELECT * FROM progress WHERE user_id=$user_id";
$result = $conn->query($sql);

$level = "Not started";
$sessions = 0;
$progress_percent = 0;


if ($result->num_rows > 0) {
    $row = $result->fetch_assoc();
    $level = $row['level'] ?? "Not started";
    $sessions = $row['sessions'] ?? 0;
    $progress_percent = $row['progress_percent'] ?? 0;
}
$conn->close();
?>

<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>Yogapathshala | Dashboard</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<style>
body, html {
    margin: 0;
    padding: 0;
    height: 100%;
    font-family: 'Segoe UI', sans-serif;
    background-image: url('img1.png');
    background-size: cover;
    background-repeat: no-repeat;
    background-position: center;
    overflow: hidden;
}

.container {
    display: flex;
    height: 100vh;
    width: 100%;
}

.sidebar {
    width: 250px;
    background: rgba(255, 255, 255, 0.25);
    backdrop-filter: blur(12px);
    padding: 20px;
    box-shadow: 2px 0 10px rgba(0, 0, 0, 0.1);
    display: flex;
    flex-direction: column;
    align-items: center;
}

.sidebar h2 {
    color: #1b5e20;
    font-size: 22px;
    margin-bottom: 20px;
    text-align: center;
}

/* Progress & Piechart in sidebar */
.progress-container, .sessions-container {
    width: 100%;
    margin-bottom: 25px;
    text-align: center;
}

.progress-container label {
    color: #1b5e20;
    font-weight: bold;
    font-size: 14px;
}

.progress-slider {
    width: 90%;
    height: 20px;
    accent-color: #034106ff;
    margin-top: 5px;
}

canvas {
    background: rgba(255, 255, 255, 0.2);
    border-radius: 15px;
    padding: 10px;
    max-width: 100%;
}

.main {
    flex: 1;
    padding: 40px;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: flex-start;
}

.main h1 {
    color: #1b5e20;
    font-size: 32px;
    margin-bottom: 10px;
    text-align: center;
}

.motivational-quote {
    font-size: 16px;
    color: #1b5e20;
    font-style: italic;
    text-align: center;
    margin-bottom: 25px;
}

.level-cards {
    display: flex;
    gap: 30px;
    flex-wrap: wrap;
    justify-content: center;
}

.level-card {
    background: rgba(255, 255, 255, 0.2);
    backdrop-filter: blur(10px);
    border-radius: 20px;
    padding: 30px 40px;
    width: 220px;
    height: 180px;
    text-align: center;
    color: #1b5e20;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
    font-size: 20px;
    font-weight: bold;
    cursor: pointer;
    transition: transform 0.3s, background 0.3s;
}

.level-card:hover {
    background: rgba(46, 125, 50, 0.3);
    transform: translateY(-5px);
}

.level-card span {
    display: block;
    font-size: 14px;
    color: #333;
    font-weight: normal;
    margin-top: 10px;
}

/* Add this inside the <style> block */

.logout-link {
    margin-top: auto; /* Pushes the link to the bottom of the sidebar */
    padding: 10px 20px;
    background: #c62828; /* Dark red background for contrast */
    color: white;
    text-decoration: none;
    border-radius: 8px;
    font-weight: bold;
    transition: background 0.3s;
    width: 80%;
    text-align: center;
}

.logout-link:hover {
    background: #e53935;
}
</style>
</head>
<body>
<div class="container">
    <aside class="sidebar">
        <h2>YOGAPATHSHALA</h2>

        <div class="progress-container">
            <label for="progressSlider">Progress: <?php echo $progress_percent; ?>%</label>
            <input type="range" min="0" max="100" value="<?php echo $progress_percent; ?>" class="progress-slider" id="progressSlider" disabled>
        </div>

        <div class="sessions-container">
            <canvas id="sessionsChart" width="200" height="200"></canvas>
        </div>
        <a href="logout.php" class="logout-link">
            Log Out 🚪
        </a>
    </aside>

    <main class="main">
        <h1>Welcome back, <?php echo htmlspecialchars($user['fname'] ?? 'User'); ?>!</h1>
        <div class="motivational-quote">"Consistency is the key to mastery. Keep practicing daily! 🌿"</div>

        <h1>Choose Your Practice Level</h1>
        <div class="level-cards">
            <div class="level-card" onclick="goToLevel('easy')">
                Easy
                <span>Start your yoga journey with gentle poses.</span>
            </div>
            <div class="level-card" onclick="goToLevel('medium')">
                Moderate
                <span>Improve strength, flexibility & balance.</span>
            </div>
            <div class="level-card" onclick="goToLevel('difficult')">
                Advanced
                <span>Master advanced asanas & breath control.</span>
            </div>
        </div>
    </main>
</div>

<script>
function goToLevel(level) {
    const userId = <?php echo json_encode($user_id); ?>;
    window.location.href = `http://127.0.0.1:5000/start_workout/${level}/${userId}`;
}

// Sessions Pie Chart
const sessionsData = {
    labels: ['Completed', 'Remaining'],
    datasets: [{
        data: [<?php echo $sessions; ?>, <?php echo max(0, 10-$sessions); ?>],
        backgroundColor: ['#2e7d32', '#c8e6c9'],
        borderWidth: 1
    }]
};

new Chart(document.getElementById('sessionsChart'), {
    type: 'doughnut',
    data: sessionsData,
    options: {
        responsive: true,
        plugins: {
            legend: { position: 'bottom', labels: { color: '#1b5e20', font: { size: 12 } } },
            title: { display: true, text: 'Sessions', color: '#1b5e20', font: { size: 14 } }
        }
    }
});
</script>
</body>
</html>
