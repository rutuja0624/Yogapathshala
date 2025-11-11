<?php
include 'db_connect.php';
if (session_status() === PHP_SESSION_NONE) {
    session_start();
}


$status = ""; // status for message display

if ($_SERVER["REQUEST_METHOD"] == "POST") {
    $fname = $_POST['fname'];
    $lname = $_POST['lname'];
    $email = $_POST['email'];
    $password = $_POST['password']; // ⚠️ still plain text
    $mobile = $_POST['mobile'];

    // Check if email already exists
    $check = "SELECT * FROM users WHERE email='$email'";
    $check_result = $conn->query($check);

    if ($check_result->num_rows > 0) {
        $status = "exists";
    } else {
        $sql = "INSERT INTO users (fname, lname, email, password, mobile, role) 
                VALUES ('$fname','$lname','$email','$password','$mobile','customer')";

        if ($conn->query($sql) === TRUE) {
            $status = "success";
        } else {
            $status = "error";
        }
    }
}
$conn->close();
?>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>Register</title>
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

    .navbar {
      width: 100%;
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 20px 50px;
      background-color: #f7f7f7;
      box-shadow: 0 2px 5px rgba(0,0,0,0.1);
      position: sticky;
      top: 0;
      z-index: 1000;
    }

    .logo {
      font-weight: bold;
      font-size: 18px;
      color: #222;
      user-select: none;
    }

    nav ul {
      list-style: none;
      display: flex;
      gap: 25px;
      margin: 0;
      padding: 0;
    }

    nav a {
      text-decoration: none;
      color: black;
      font-size: 16px;
      transition: color 0.3s ease;
    }

    nav a:hover {
      color: orange;
    }

    .form-container {
      background: rgba(255, 255, 255, 0.2);
      backdrop-filter: blur(10px);
      padding: 40px;
      border-radius: 15px;
      box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
      width: 300px;
      text-align: center;
      margin-top: 50px;
      position: relative;
    }

    .form-container.shake {
      animation: shake 0.4s ease;
    }

    @keyframes shake {
      0%, 100% { transform: translateX(0); }
      20%, 60% { transform: translateX(-10px); }
      40%, 80% { transform: translateX(10px); }
    }

    .form-container h2 {
      margin-bottom: 20px;
      font-family: 'Courier New', Courier, monospace;
      font-weight: 700;
      font-size: 28px;
      color: #333;
      min-height: 1.2em;
      user-select: none;
      letter-spacing: 2px;
      position: relative;
    }

    .form-container h2::after {
      content: '|';
      position: absolute;
      right: -10px;
      top: 0;
      color: orange;
      animation: blink 1.2s infinite;
      font-weight: 900;
    }

    @keyframes blink {
      0%, 50% { opacity: 1; }
      50.1%, 100% { opacity: 0; }
    }

    input:focus {
      outline: none;
      box-shadow: 0 0 8px 2px orange;
      border-radius: 5px;
      transition: box-shadow 0.3s ease;
    }

    .form-container input {
      width: 100%;
      padding: 10px;
      margin: 10px 0;
      border: none;
      border-radius: 5px;
      font-size: 14px;
      transition: box-shadow 0.3s ease;
    }

    .form-container button {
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

    .form-container button:hover {
      background-color: darkorange;
    }

    .form-container a {
      display: block;
      margin-top: 15px;
      color: black;
      text-decoration: none;
      font-size: 14px;
      transition: color 0.3s ease;
    }

    .form-container a:hover {
      color: orange;
    }

    .success-message {
      position: absolute;
      top: -40px;
      left: 50%;
      transform: translateX(-50%);
      background: #28a745;
      color: white;
      padding: 8px 20px;
      border-radius: 20px;
      font-size: 14px;
      opacity: 0;
      pointer-events: none;
      transition: opacity 0.5s ease;
      user-select: none;
    }

    .success-message.show {
      opacity: 1;
      pointer-events: auto;
    }
  </style>
</head>
<body>
  <!-- Navbar -->
  <header class="navbar">
    <div class="logo">YOGAPATHSHALA</div>
    <nav>
      <ul>
        <li><a href="index.html">Home</a></li>
        <li><a href="aboutus.html">About us</a></li>
        <li><a href="blog.html">Blog</a></li>
        <li><a href="contactus.html">Contact us</a></li>
        <li><a href="login.php">Login</a></li>
        <li><a href="register.php">Register</a></li>
      </ul>
    </nav>
  </header>

  <!-- Register Form -->
  <div class="form-container">
    <?php if ($status == "success"): ?>
      <div class="success-message show" id="status-msg">🎉 Registration Successful! Welcome aboard</div>
    <?php elseif ($status == "exists"): ?>
      <div class="success-message show" id="status-msg" style="background:red;">⚠️ Email already registered!</div>
    <?php elseif ($status == "error"): ?>
      <div class="success-message show" id="status-msg" style="background:red;">❌ Something went wrong. Please try again.</div>
    <?php endif; ?>

    <h2 id="typing-heading"></h2>

    <form id="register-form" action="register.php" method="POST">
      <input type="text" placeholder="First Name" name="fname" required>
      <input type="text" placeholder="Last Name" name="lname" required>
      <input type="email" placeholder="Email" name="email" required>
      <input type="password" placeholder="Password" name="password" required>
      <input type="text" placeholder="Mobile Number" name="mobile" required>
      <button type="submit">Register</button>
    </form>

    <a href="login.php">Already have an account? Login</a>
    <a href="index.html">← Back to Home</a>
  </div>

  <!-- JS -->
  <script>
    const text = "Register";
    const heading = document.getElementById("typing-heading");
    let index = 0;

    function typeHeading() {
      if(index < text.length) {
        heading.textContent += text.charAt(index);
        index++;
        setTimeout(typeHeading, 150);
      }
    }

    window.onload = () => typeHeading();

    // Auto-hide messages after 3 sec
    window.addEventListener("DOMContentLoaded", () => {
      const msg = document.getElementById("status-msg");
      if (msg) {
        setTimeout(() => {
          msg.style.opacity = "0";
          setTimeout(() => msg.remove(), 500);
        }, 3000);
      }
    });
  </script>
</body>
</html>
