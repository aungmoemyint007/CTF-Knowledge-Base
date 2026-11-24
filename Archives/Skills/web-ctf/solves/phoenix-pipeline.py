#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import re
import sys
import time

import requests


BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://154.57.164.68:32425"


PATCHES = {
    "app/Controllers/AuthController.php": """<?php
require_once __DIR__ . '/../Models/Database.php';

class AuthController {
    public static function showLogin() {
        require __DIR__ . '/../Views/login.php';
    }
    public static function showRegister() {
        require __DIR__ . '/../Views/register.php';
    }
    public static function login() {
        $db = Database::getInstance()->getConnection();
        $username = $_POST['username'] ?? '';
        $password = $_POST['password'] ?? '';
        $stmt = $db->prepare('SELECT * FROM users WHERE username = ?');
        $stmt->execute([$username]);
        $user = $stmt->fetch(PDO::FETCH_ASSOC);
        if ($user && password_verify($password, $user['password'])) {
            $_SESSION['username'] = $user['username'];
            $_SESSION['area'] = $user['area'];
            header('Location: ' . ($user['username'] === 'admin' ? '/challenge/admin' : '/challenge/operator'));
            exit;
        }
        $error = 'Invalid credentials';
        require __DIR__ . '/../Views/login.php';
    }
    public static function logout() {
        session_unset();
        session_destroy();
        header('Location: /challenge/login');
        exit;
    }
    public static function register() {
        $db = Database::getInstance()->getConnection();
        $username = $_POST['username'] ?? '';
        $password = $_POST['password'] ?? '';
        $area = $_POST['area'] ?? '';

        $stmt = $db->prepare('SELECT * FROM users WHERE username = ?');
        $stmt->execute([$username]);
        if ($stmt->fetch()) {
            unset($_SESSION['username'], $_SESSION['area']);
            header('Location: /challenge/username-exists');
            exit;
        }

        $hash = password_hash($password, PASSWORD_DEFAULT);
        $stmt = $db->prepare('INSERT INTO users (username, password, role, area) VALUES (?, ?, ?, ?)');
        $stmt->execute([$username, $hash, 'operator', $area]);

        $_SESSION['username'] = $username;
        $_SESSION['area'] = $area;

        header('Location: /challenge/operator');
        exit;
    }
    public static function usernameExists() {
        unset($_SESSION['username'], $_SESSION['area']);
        require __DIR__ . '/../Views/username_exists.php';
    }
}
""",
    "app/Controllers/OperatorController.php": """<?php
require_once __DIR__ . '/../Models/Database.php';

class OperatorController {
    public static function dashboard() {
        if (!isset($_SESSION['username']) || $_SESSION['username'] === 'admin') {
            header('Location: /challenge/login'); exit;
        }
        $db = Database::getInstance()->getConnection();
        $area = $_SESSION['area'] ?? '';
        $stmt = $db->prepare('SELECT * FROM infrastructure WHERE area = ? ORDER BY name');
        $stmt->execute([$area]);
        $infra = $stmt->fetchAll(PDO::FETCH_ASSOC);
        require __DIR__ . '/../Views/operator_dashboard.php';
    }
    public static function showReportForm() {
        if (!isset($_SESSION['username']) || $_SESSION['username'] === 'admin') {
            header('Location: /challenge/login'); exit;
        }
        $db = Database::getInstance()->getConnection();
        $area = $_SESSION['area'] ?? '';
        $stmt = $db->prepare('SELECT * FROM infrastructure WHERE area = ? ORDER BY name');
        $stmt->execute([$area]);
        $infra = $stmt->fetchAll(PDO::FETCH_ASSOC);
        require __DIR__ . '/../Views/report_form.php';
    }
    public static function submitReport() {
        if (!isset($_SESSION['username']) || $_SESSION['username'] === 'admin') {
            header('Location: /challenge/login'); exit;
        }

        $db = Database::getInstance()->getConnection();
        $user_id = self::getUserId($_SESSION['username']);
        $infra_id = $_POST['infra_id'] ?? '';
        $description = $_POST['description'] ?? '';
        $area = $_SESSION['area'];

        $showFormWithError = function($errorMessage) use ($db, $area) {
            $error = $errorMessage;
            $stmt = $db->prepare('SELECT * FROM infrastructure WHERE area = ? ORDER BY name');
            $stmt->execute([$area]);
            $infra = $stmt->fetchAll(PDO::FETCH_ASSOC);
            require __DIR__ . '/../Views/report_form.php';
        };

        if (empty($infra_id) || empty($description)) {
            $showFormWithError('All fields are required.');
            return;
        }

        $stmt = $db->prepare('SELECT id FROM infrastructure WHERE id = ? AND area = ?');
        $stmt->execute([$infra_id, $area]);
        if (!$stmt->fetch()) {
            $showFormWithError('Invalid infrastructure selected.');
            return;
        }

        if (!isset($_FILES['photo']) || $_FILES['photo']['error'] !== UPLOAD_ERR_OK) {
            $showFormWithError('Photo documentation is required.');
            return;
        }

        $maxFileSize = 10 * 1024 * 1024;
        if ($_FILES['photo']['size'] > $maxFileSize) {
            $showFormWithError('File size too large. Maximum allowed size is 10MB.');
            return;
        }

        $original = $_FILES['photo']['name'];
        $ext = strtolower(pathinfo($original, PATHINFO_EXTENSION));
        $tmp_name = $_FILES['photo']['tmp_name'];
        $date = date('Y_m_d');
        $rand = md5($original);

        $allowed = ['jpg','jpeg','png','gif','bmp','webp'];
        if (!in_array($ext, $allowed, true)) {
            $showFormWithError('Invalid file extension. Only image files (JPG, PNG, GIF, BMP, WEBP) are allowed.');
            return;
        }

        $finfo = finfo_open(FILEINFO_MIME_TYPE);
        $mime = finfo_file($finfo, $tmp_name);
        finfo_close($finfo);

        if (strpos($mime, 'image/') !== 0) {
            $showFormWithError('Invalid file type. Only image files are allowed.');
            return;
        }

        $infra_name = self::getInfraName($infra_id);
        $final = __DIR__ . '/../uploads/documentation_' . $area . '_' . preg_replace('/\\W/','',$infra_name) . "_" . $rand . '_' . $date . '.' . $ext;

        if (!move_uploaded_file($tmp_name, $final)) {
            $showFormWithError('Failed to save file. Please try again.');
            return;
        }

        $photo_path = basename($final);

        try {
            $stmt = $db->prepare('INSERT INTO reports (user_id, infra_id, area, description, photo_path) VALUES (?, ?, ?, ?, ?)');
            $stmt->execute([$user_id, $infra_id, $area, $description, $photo_path]);
            header('Location: /challenge/reports');
            exit;
        } catch (Exception $e) {
            unlink($final);
            $showFormWithError('Failed to save report. Please try again.');
            return;
        }
    }
    public static function reports() {
        if (!isset($_SESSION['username']) || $_SESSION['username'] === 'admin') {
            header('Location: /challenge/login'); exit;
        }
        $db = Database::getInstance()->getConnection();
        $user_id = self::getUserId($_SESSION['username']);
        $stmt = $db->prepare('SELECT r.*, i.name as infra_name FROM reports r JOIN infrastructure i ON r.infra_id = i.id WHERE r.user_id = ? ORDER BY r.created_at DESC');
        $stmt->execute([$user_id]);
        $reports = $stmt->fetchAll(PDO::FETCH_ASSOC);
        require __DIR__ . '/../Views/reports.php';
    }
    private static function getUserId($username) {
        $db = Database::getInstance()->getConnection();
        $stmt = $db->prepare('SELECT id FROM users WHERE username = ?');
        $stmt->execute([$username]);
        $user = $stmt->fetch(PDO::FETCH_ASSOC);
        return $user['id'] ?? 0;
    }
    private static function getInfraName($infra_id) {
        $db = Database::getInstance()->getConnection();
        $stmt = $db->prepare('SELECT name FROM infrastructure WHERE id = ?');
        $stmt->execute([$infra_id]);
        $infra = $stmt->fetch(PDO::FETCH_ASSOC);
        return $infra['name'] ?? 'unknown';
    }
}
""",
}


def push_file(session: requests.Session, api: str, path: str, content: str) -> None:
    delete = session.delete(f"{api}/delete", json={"path": path}, timeout=15)
    print(path, "delete", delete.status_code)
    create = session.post(f"{api}/create-file", json={"path": path, "content": content}, timeout=60)
    print(path, "create", create.status_code)
    create.raise_for_status()

    check = session.get(f"{api}/file", params={"path": path}, timeout=15)
    check.raise_for_status()
    remote = check.json()["content"]
    assert hashlib.sha256(remote.encode()).hexdigest() == hashlib.sha256(content.encode()).hexdigest()


def main() -> int:
    started = time.time()
    api = f"{BASE}/api"
    s = requests.Session()

    for path, content in PATCHES.items():
        push_file(s, api, path, content)

    verify = s.get(f"{api}/verify", timeout=40)
    print("verify", verify.status_code, verify.text)
    flag = re.search(r"HTB\{[^}]+\}", verify.text)
    if not flag:
        raise SystemExit("flag not found")

    print(flag.group(0))
    print(f"runtime: {time.time() - started:.2f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
