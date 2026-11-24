#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import re
import sys
import time

import requests


BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://154.57.164.81:31899"


PATCH = """import fs from 'fs';
import crypto from 'crypto';
import path from 'path';
import { fileURLToPath } from 'url';
import { dirname } from 'path';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);

const USERS_FILE = path.join(__dirname, '..', 'users.txt');
const VALID_ROLES = new Set(['operator', 'admin']);
const USERNAME_PATTERN = /^[A-Za-z0-9_]{3,32}$/;

export function isValidUsername(username) {
    return typeof username === 'string' && USERNAME_PATTERN.test(username);
}

function isValidRole(role) {
    return typeof role === 'string' && VALID_ROLES.has(role);
}

// Hash password using SHA256
export function hashPassword(password) {
    return crypto.createHash('sha256').update(password).digest('hex');
}

// Read users from text file
export function readUsers() {
    try {
        if (!fs.existsSync(USERS_FILE)) {
            return [];
        }

        const data = fs.readFileSync(USERS_FILE, 'utf8');
        const lines = data.trim().split('\\n').filter(line => line.trim());

        const users = [];
        for (const line of lines) {
            try {
                const parts = line.split('|');
                if (parts.length !== 3) continue;
                const [username, password, role] = parts;
                if (!isValidUsername(username.trim()) || !isValidRole(role.trim())) {
                    continue;
                }

                users.push({
                    username: username.trim(),
                    password: password.trim(),
                    role: role.trim()
                });
            } catch (e) {
                // Skip this line if splitting or processing fails
                continue;
            }
        }
        return users;
    } catch (error) {
        console.error('Error reading users file:', error);
        return [];
    }
}

// Write users to text file
export function writeUsers(users) {
    try {
        const data = users.map(user =>
            `${user.username}|${user.password}|${user.role}`
        ).join('\\n');

        fs.writeFileSync(USERS_FILE, data + '\\n', 'utf8');
        return true;
    } catch (error) {
        console.error('Error writing users file:', error);
        return false;
    }
}

// Find user by username
export function findUserByUsername(username) {
    const users = readUsers();
    return users.find(user => user.username === username);
}

// Authenticate user
export function authenticateUser(username, password) {
    const user = findUserByUsername(username);
    if (!user) {
        return null;
    }

    const hashedPassword = hashPassword(password);
    if (user.password === hashedPassword) {
        return {
            username: user.username,
            role: user.role
        };
    }

    return null;
}

// Add new user
export function addUser(username, password, role = 'operator') {
    if (!isValidUsername(username) || !isValidRole(role)) {
        return false;
    }

    const users = readUsers();

    // Check if username already exists
    if (users.find(user => user.username === username)) {
        return false;
    }

    // Add new user
    const newUser = {
        username,
        password: hashPassword(password),
        role
    };

    users.push(newUser);
    return writeUsers(users);
}
"""


def main() -> int:
    started = time.time()
    api = f"{BASE}/api"
    s = requests.Session()

    delete = s.delete(f"{api}/delete", json={"path": "utils/db.js"}, timeout=10)
    print("delete", delete.status_code)

    create = s.post(
        f"{api}/create-file",
        json={"path": "utils/db.js", "content": PATCH},
        timeout=60,
    )
    print("create", create.status_code)
    create.raise_for_status()

    remote = s.get(f"{api}/file", params={"path": "utils/db.js"}, timeout=10)
    remote.raise_for_status()
    assert hashlib.sha256(remote.json()["content"].encode()).hexdigest() == hashlib.sha256(PATCH.encode()).hexdigest()

    restart = s.post(f"{api}/restart", timeout=20)
    print("restart", restart.status_code)
    time.sleep(5)

    verify = s.get(f"{api}/verify", timeout=30)
    print("verify", verify.status_code, verify.text)
    flag = re.search(r"HTB\{[^}]+\}", verify.text)
    if not flag:
        raise SystemExit("flag not found")

    print(flag.group(0))
    print(f"runtime: {time.time() - started:.2f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
