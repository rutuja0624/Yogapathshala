<?php
include 'db_connect.php';
if (session_status() === PHP_SESSION_NONE) {
    session_start();
}

$error = ""; // for error handling

if ($_SERVER["REQUEST_METHOD"] == "POST") {
    $email = $_POST['email'];
    $password = $_POST['password']; // ⚠️ still plain text (not secure)

    $sql = "SELECT * FROM users WHERE email='$email'";
    $result = $conn->query($sql);

    if ($result->num_rows == 1) {
        $user = $result->fetch_assoc();
        if ($user['password'] === $password) {
            $_SESSION['user_id'] = $user['id'];
            $_SESSION['role'] = $user['role'];
            $_SESSION['fname'] = $row['fname'];

            if ($user['role'] == 'admin') {
                header("Location: admin_dashboard.php");
                exit();
            } else {
                header("Location: customer_dashboard.php");
                exit();
            }
        } else {
            $error = "invalid"; // wrong password
        }
    } else {
        $error = "notfound"; // email not registered
    }
}
$conn->close();
?>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>Login | Yogapathshala</title>
  <style>
    body {
      margin: 0;
      font-family: Arial, sans-serif;
      background-image: url('img1.png');
      background-size: cover;
      background-repeat: no-repeat;
      background-position: center;
      display: flex;
      flex-direction: column;
      align-items: center;
      min-height: 100vh;
    }

    .form-container {
      background: rgba(255, 255, 255, 0.3);
      backdrop-filter: blur(10px);
      padding: 40px;
      border-radius: 15px;
      box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
      width: 320px;
      text-align: center;
      margin-top: 80px;
    }

    .form-container h2 {
      margin-bottom: 20px;
      font-family: 'Courier New', Courier, monospace;
      font-weight: 700;
      font-size: 28px;
      color: #333;
    }

    input {
      width: 100%;
      padding: 10px;
      margin: 10px 0;
      border: none;
      border-radius: 5px;
      font-size: 14px;
    }

    button {
      width: 100%;
      padding: 10px;
      background-color: orange;
      color: white;
      border: none;
      border-radius: 5px;
      font-size: 16px;
      cursor: pointer;
      margin-top: 10px;
      transition: background-color 0.3s ease;
    }

    button:hover {
      background-color: darkorange;
    }

    .error {
      color: red;
      font-size: 14px;
      margin-top: 10px;
    }

    .links {
      margin-top: 15px;
    }

    .links a {
      color: black;
      text-decoration: none;
      margin: 0 5px;
      font-size: 14px;
    }

    .links a:hover {
      color: orange;
    }
  </style>
</head>
<body>

  <div class="form-container">
    <h2>Login</h2>
    <form id="login-form" method="POST" action="login.php">
      <input type="email" name="email" placeholder="Email" required>
      <input type="password" name="password" placeholder="Password" required>
      <button type="submit">Login</button>

      <?php if ($error == "invalid"): ?>
        <p class="error">❌ Invalid password!</p>
      <?php elseif ($error == "notfound"): ?>
        <p class="error">⚠️ Email not registered!</p>
      <?php endif; ?>
    </form>

    <div class="links">
      <a href="register.php">Don't have an account? Register</a><br>
      <a href="index.html">← Back to Home</a>
    </div>
  </div>

</body>
</html>
