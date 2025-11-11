<?php
if (session_status() === PHP_SESSION_NONE) {
    session_start();
}
include 'db_connect.php';

// ✅ Only allow admins
if (!isset($_SESSION['role']) || $_SESSION['role'] !== 'admin') {
    header("Location: login.php");
    exit();
}

// ==========================================================
// NEW LOGIC: Function to determine user level based on progress percentage
// ==========================================================
function determine_level_by_progress($progress_percent) {
    // If progress is NULL or 0, categorize as 'Not Started'
    if ($progress_percent === null || $progress_percent < 1) {
        return 'Not Started';
    }
    
    $progress_percent = (float)$progress_percent;

    // Advanced: Mastered 90% or more of the entire curriculum
    if ($progress_percent >= 90.0) {
        return 'Advanced';
    }
    
    // Moderate: Mastered 50% or more of the curriculum
    elseif ($progress_percent >= 50.0) { 
        return 'Moderate';
    }
    else{
    
    // Beginner: User has started and mastered some poses (1% to 49%)
    return 'Beginner';
    }
}

// Fetch users + progress
// NOTE: We now fetch the new 'mastered_pose_count' but rely on 'progress_percent' 
// being accurately updated by the Flask app.
$sql = "
   SELECT 
    u.id, 
    CONCAT(u.fname, ' ', u.lname) AS name, 
    u.email, 
     COALESCE(p.level, 'Not Started') AS level, 
    COALESCE(p.mastered_pose_count, 0) AS mastered_pose_count,  
    COALESCE(p.progress_percent, 0) AS progress_percent, 
    COALESCE(p.sessions, 0) AS sessions, 
    COALESCE(p.status, 'inactive') AS status
FROM users u
LEFT JOIN progress p ON u.id = p.user_id
WHERE u.role != 'admin'
ORDER BY u.id ASC
";
$result = $conn->query($sql);

$users_raw = [];
while ($row = $result->fetch_assoc()) {
    $users_raw[] = $row;
}

$users = [];
$seenEmails = [];

foreach ($users_raw as $u) {
    $emailKey = strtolower(trim($u['email'] ?? ''));
    if ($emailKey && !isset($seenEmails[$emailKey])) {
        $seenEmails[$emailKey] = true;

        // Add photo placeholder
        $u['photo'] = "https://ui-avatars.com/api/?name=" . urlencode($u['name']);

        // Derive level using progress
        $derived_level = determine_level_by_progress($u['progress_percent']);
        $u['derived_level'] = $derived_level;

        $users[] = $u;
    }
}

// 🔹 Prepare level distribution for charts
// ==========================================================
$levelData = [
    'beginner' => 0,
    'moderate' => 0,
    'advanced' => 0,
    'not started' => 0
];

foreach ($users as $u) {
    $key = strtolower($u['derived_level']);
    if (isset($levelData[$key])) {
        $levelData[$key]++;
    } else {
        $levelData['not started']++;
    }
}

if ($levelData['not started'] == 0) {
    unset($levelData['not started']);
}

// Fetch aggregate stats (UNCHANGED)
$statsSql = "
    SELECT 
        COUNT(DISTINCT u.id) AS total_users,
        IFNULL(SUM(p.sessions), 0) AS total_sessions,
        IFNULL(AVG(p.progress_percent), 0) AS avg_progress,
        SUM(CASE WHEN p.status = 'active' THEN 1 ELSE 0 END) AS active_users
    FROM users u
    LEFT JOIN progress p ON u.id = p.user_id
    WHERE u.role != 'admin'
";
$statsResult = $conn->query($statsSql);
$stats = $statsResult->fetch_assoc();

$conn->close();
?>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>Yogapathshala – Admin Dashboard</title>
  <link rel="stylesheet" href="admin_dashboard.css">
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head>
<body>
  <div class="dashboard-container">
    <header>
    <div>
    <h1>🌿 Yogapathshala Admin Dashboard</h1>
    <p>View and track user progress with ease</p>
  </div>
  <a href="logout.php" class="header-logout-link">
            Log Out
        </a>
    </header>

    <section id="stats">
      <div class="stat-card" id="cardTotal">
        <h2 id="totalUsers"><?php echo $stats['total_users'] ?? 0; ?></h2>
        <p>Total Users</p>
      </div>
      <div class="stat-card" id="cardActive">
        <h2 id="activeUsers"><?php echo $stats['active_users'] ?? 0; ?></h2>
        <p>Active Users Sessions</p>
      </div>
      <div class="stat-card" id="cardProgress">
        <h2 id="avgProgress"><?php echo round($stats['avg_progress'] ?? 0, 1); ?>%</h2>
        <p>Avg Progress</p>
      </div>
      <div class="stat-card" id="cardSessions">
        <h2 id="totalSessions"><?php echo $stats['total_sessions'] ?? 0; ?></h2>
        <p>Total Sessions</p>
      </div>
    </section>

    <section id="filters">
      <input type="text" id="searchBox" placeholder="🔍 Search name or email">
      <select id="levelFilter">
        <option value="all">All Levels</option>
        <option value="beginner">Beginner</option>
        <option value="moderate">Moderate</option>
        <option value="advanced">Advanced</option>
        <option value="not started">Not Started</option>
      </select>
      <select id="statusFilter">
        <option value="all">All Statuses</option>
        <option value="active">Active</option>
        <option value="inactive">Inactive</option>
      </select>
      <button id="exportBtn">⬇ Export CSV</button>
    </section>

    <section id="chartsContainer">
      <div class="chart-card">
        <h3>📊 Level Distribution</h3>
        <canvas id="levelChart"></canvas>
      </div>
      <div class="chart-card">
        <h3>📈 Sessions per User</h3>
        <canvas id="sessionsChart"></canvas>
      </div>
      <div class="chart-card">
        <h3>👥 Status (Active vs Inactive)</h3>
        <canvas id="statusChart"></canvas>
      </div>
      <div class="chart-card heatmap-card">
        <h3>📅 User Engagement Heatmap</h3>
        <canvas id="heatmapChart"></canvas>
      </div>
    </section>

    <section id="userTableSection">
      <h3>👥 Users</h3>
      <table id="userTable">
        <thead>
          <tr>
            <th></th>
            <th data-sort="name">Name</th>
            <th data-sort="email">Email</th>
            <th data-sort="level">Level</th>
            <th data-sort="progress">Progress</th>
            <th data-sort="sessions">Sessions</th>
            <th data-sort="status">Status</th>
          </tr>
        </thead>
        <tbody>
          <?php foreach ($users as $user): ?>
            <tr data-level="<?php echo strtolower($user['derived_level']); ?>" data-status="<?php echo strtolower($user['status'] ?? 'inactive'); ?>">
              <td><img src="<?php echo $user['photo']; ?>" alt="Avatar"></td>
              <td><?php echo htmlspecialchars($user['name']); ?></td>
              <td><?php echo htmlspecialchars($user['email']); ?></td>
              <td><?php echo htmlspecialchars($user['derived_level']); ?></td> 
              <td>
                <div class="progressBar">
                  <div class="progressFill" style="width: <?php echo $user['progress_percent'] ?? 0; ?>%;"></div>
                </div>
                <span><?php echo round($user['progress_percent'] ?? 0, 1); ?>%</span>
              </td>
              <td><?php echo $user['sessions'] ?? 0; ?></td>
              <td><?php echo htmlspecialchars($user['status'] ?? 'inactive'); ?></td>
            </tr>
          <?php endforeach; ?>
        </tbody>
      </table>
      <button id="backToTopBtn">⬆ Back to Top</button>
    </section>
  </div>
 
  

  <script>
    // Pass PHP variables to JS
    // We pass the full $users array, which now includes 'derived_level' for each user
    let users = <?php echo json_encode($users, JSON_NUMERIC_CHECK); ?>;
    let stats = <?php echo json_encode($stats, JSON_NUMERIC_CHECK); ?>;
    let levelData = <?php echo json_encode($levelData, JSON_NUMERIC_CHECK); ?>;
    </script>
  <script src="admin_dashboard.js"></script>

 
  
</body>
</html>