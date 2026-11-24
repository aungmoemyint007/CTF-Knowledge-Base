#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import re
import sys
import time

import requests


BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://154.57.164.74:30170"


PATCH = """import db from '../utils/database.js';

const BLOCKED_KEYS = new Set(['__proto__', 'prototype', 'constructor']);

function isPlainObject(value) {
  return Object.prototype.toString.call(value) === '[object Object]';
}

function deepMerge(target, source) {
  for (let key in source) {
    if (BLOCKED_KEYS.has(key)) {
      continue;
    }

    if (isPlainObject(source[key])) {
      if (!isPlainObject(target[key])) target[key] = {};
      deepMerge(target[key], source[key]);
    } else {
      target[key] = source[key];
    }
  }
  return target;
}

export function updateProfile(userId, profileData) {
  return new Promise((resolve, reject) => {
    db.get('SELECT profile FROM users WHERE id = ?', [userId], (err, user) => {
      if (err || !user) {
        return reject(new Error('User not found'));
      }

      try {
        let currentProfile = JSON.parse(user.profile || '{}');
        const updatedProfile = deepMerge(currentProfile, profileData);

        db.run('UPDATE users SET profile = ? WHERE id = ?',
          [JSON.stringify(updatedProfile), userId], (err) => {
          if (err) {
            return reject(new Error('Failed to update profile'));
          }

          resolve(updatedProfile);
        });
      } catch (error) {
        reject(new Error('Invalid profile format'));
      }
    });
  });
}

export function updateSettings(userId, settingsData) {
  return new Promise((resolve, reject) => {
    db.get('SELECT settings FROM users WHERE id = ?', [userId], (err, user) => {
      if (err || !user) {
        return reject(new Error('User not found'));
      }

      try {
        let currentSettings = JSON.parse(user.settings || '{}');
        const updatedSettings = { ...currentSettings, ...settingsData };

        db.run('UPDATE users SET settings = ? WHERE id = ?',
          [JSON.stringify(updatedSettings), userId], (err) => {
          if (err) {
            return reject(new Error('Failed to update settings'));
          }

          resolve(updatedSettings);
        });
      } catch (error) {
        reject(new Error('Invalid settings format'));
      }
    });
  });
}


export function getUser(userId) {
  return new Promise((resolve, reject) => {
    db.get('SELECT username, role, profile, settings FROM users WHERE id = ?', [userId], (err, user) => {
      if (err || !user) {
        return reject(new Error('User not found'));
      }

      try {
        resolve(user);
      } catch (error) {
        reject(new Error('Failed to get user'));
      }
    });
  });
}
"""


def main() -> int:
    started = time.time()
    api = f"{BASE}/api"
    remote_path = "routes/profile.js"
    s = requests.Session()

    delete = s.delete(f"{api}/delete", json={"path": remote_path}, timeout=15)
    print("delete", delete.status_code)

    create = s.post(
        f"{api}/create-file",
        json={"path": remote_path, "content": PATCH},
        timeout=60,
    )
    print("create", create.status_code)
    create.raise_for_status()

    check = s.get(f"{api}/file", params={"path": remote_path}, timeout=15)
    check.raise_for_status()
    remote = check.json()["content"]
    assert hashlib.sha256(remote.encode()).hexdigest() == hashlib.sha256(PATCH.encode()).hexdigest()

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
