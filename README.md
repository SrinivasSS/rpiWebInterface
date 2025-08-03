# 🛠️ Pi Admin Panel

[![Python](https://img.shields.io/badge/Python-3.7%2B-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-Web%20Framework-green.svg)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/License-MIT-lightgrey.svg)](#license)

A lightweight web-based SSH command runner built with Flask. Designed for Raspberry Pi or any Linux host, this tool lets you securely execute remote commands, save frequently used commands, and manage sessions—all from a browser.

---

## 🚀 Features

- 🔐 Secure SSH command execution via Paramiko
- 📜 Command history with one-click re-run
- 🧠 Session-based credential storage (username, password, working directory)
- 🏠 Default working directory support (`/home` or configurable)
- 🧼 Manual session clearing
- 🖥️ System info display (optional)

---

## 📦 Requirements

- Python 3.7+
- Flask
- Paramiko

Install dependencies:

```bash
pip install flask paramiko

📁 File Structure

pi_admin_panel/
├── app.py                 # Main Flask app
├── commands.txt           # Saved command history
├── templates/             # Optional: move HTML here if using render_template
└── README.md              # You're reading it!

⚙️ Usage

1. Run the App

python app.py

Or set it up as a systemd service for persistent access.

2. Access the Panel

Open your browser and go to:

http://localhost:5000

3. Execute SSH Commands

Enter host, username, password, working directory, and command

Click Run SSH Command

View output and saved commands below

🧠 Session Behavior

Credentials and working directory are stored in memory for the session

Saved commands are stored in commands.txt

Click Clear Saved Credentials to reset session

🔧 Configuration

Change Default Working Directory

In app.py, modify:

session["workdir"] = request.form.get("workdir", "/home")

Change Command History File Location

COMMAND_HISTORY_FILE = "/opt/pi_admin_panel/commands.txt"

Or use:

COMMAND_HISTORY_FILE = os.path.expanduser("~/pi_admin_commands.txt")

🛡️ Security Notes

Passwords are stored in session memory, not on disk

Use HTTPS and authentication if deploying publicly

Limit access to trusted users

📌 To-Do / Ideas

🔑 SSH key-based authentication

🧩 User profiles and saved hosts

📊 Command output logging with timestamps

🖼️ Web-based file browser or SCP integration

📄 License

This project is licensed under the MIT License. See the LICENSE file for details.
