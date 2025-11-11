<?php
$host = "localhost";
$user = "root";   // default XAMPP MySQL user
$pass = "";       // leave blank in XAMPP
$db   = "yogapathshala";

$conn = new mysqli($host, $user, $pass, $db);

if ($conn->connect_error) {
    die("Connection failed: " . $conn->connect_error);
}
?>
