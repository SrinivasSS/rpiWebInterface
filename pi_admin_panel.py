from flask import Flask, request, render_template_string, session, redirect, url_for
import paramiko
import os
import psutil
import platform

app = Flask(__name__)
app.secret_key = os.urandom(24)

# HTML Template
TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
  <title>Raspberry Pi Admin Panel</title>
  <style>
    body {
      background-color: #121212;
      color: #e0e0e0;
      font-family: Arial, sans-serif;
      padding: 20px;
    }
    h2 {
      color: #90caf9;
    }
    input[type="text"], input[type="password"] {
      background-color: #1e1e1e;
      color: #e0e0e0;
      border: 1px solid #333;
      padding: 5px;
      margin: 5px 0;
      width: 300px;
    }
    input[type="submit"] {
      background-color: #1976d2;
      color: white;
      border: none;
      padding: 8px 16px;
      cursor: pointer;
    }
    input[type="submit"]:hover {
      background-color: #1565c0;
    }
    ul {
      list-style-type: none;
      padding-left: 0;
    }
    li {
      background-color: #1e1e1e;
      margin: 2px 0;
      padding: 5px;
      border: 1px solid #333;
    }
    pre {
      background-color: #1e1e1e;
      padding: 10px;
      border: 1px solid #333;
      overflow-x: auto;
    }
    form {
      margin-bottom: 20px;
    }
  </style>
</head>
<body>
<h2>🖥️ System Info</h2>
<ul>
  <li><b>Platform:</b> {{ sys_info['platform'] }}</li>
  <li><b>CPU Usage:</b> {{ sys_info['cpu'] }}%</li>
  <li><b>Memory Usage:</b> {{ sys_info['memory'] }}%</li>
  <li><b>Disk Usage:</b> {{ sys_info['disk'] }}%</li>
</ul>

<h2>📁 File Browser</h2>
<form method="get" action="/files">
  <input type="text" name="path" placeholder="/home/pi" />
  <input type="submit" value="Browse" />
</form>
{% if files %}
  <ul>
    {% for f in files %}
      <li>{{ f }}</li>
    {% endfor %}
  </ul>
{% endif %}

<h2>🔐 Run SSH Command</h2>
<form method="post" action="/ssh">
  Host: <input type="text" name="host" value="{{ session.get('host', '') }}"><br>
  Username: <input type="text" name="user" value="{{ session.get('user', '') }}"><br>
  Password: <input type="password" name="password" value="{{ session.get('password', '') }}"><br>
  Working Directory: <input type="text" name="workdir" value="{{ session.get('workdir', '/home') }}"><br>
  Command: <input type="text" name="command"><br>
  <input type="submit" value="Run SSH Command">
</form>
{% if ssh_output %}
  <pre>{{ ssh_output }}</pre>
{% endif %}
<h2>📜 Saved Commands</h2>
<ul>
  {% for cmd in commands %}
    <li>
      <form method="post" action="/ssh" style="display:inline;">
        <input type="hidden" name="host" value="{{ request.form.get('host', '') }}">
        <input type="hidden" name="user" value="{{ request.form.get('user', '') }}">
        <input type="hidden" name="password" value="{{ request.form.get('password', '') }}">
        <input type="hidden" name="workdir" value="{{ session.get('workdir', '/home') }}">
        <input type="hidden" name="command" value="{{ cmd }}">
        <input type="submit" value="{{ cmd }}">
      </form>
    </li>
  {% endfor %}
</ul>
<p><a href="/clear_session">🔓 Clear Saved Credentials</a></p>
</body>
</html>
"""

COMMAND_HISTORY_FILE = "/opt/pi_admin_panel/commands.txt"

def save_command(command):
    with open(COMMAND_HISTORY_FILE, "a") as f:
        f.write(command.strip() + "\n")

def load_commands():
    if not os.path.exists(COMMAND_HISTORY_FILE):
        return []
    with open(COMMAND_HISTORY_FILE, "r") as f:
        return list(dict.fromkeys([line.strip() for line in f if line.strip()]))

def get_system_info():
    return {
        "platform": platform.platform(),
        "cpu": psutil.cpu_percent(interval=1),
        "memory": psutil.virtual_memory().percent,
        "disk": psutil.disk_usage('/').percent
    }

@app.route("/", methods=["GET"])
def index():
    return render_template_string(TEMPLATE, sys_info=get_system_info())

@app.route("/files", methods=["GET"])
def files():
    path = request.args.get("path", "/home/pi")
    try:
        files = os.listdir(path)
    except Exception as e:
        files = [f"Error: {str(e)}"]
    return render_template_string(TEMPLATE, sys_info=get_system_info(), files=files)

@app.route("/ssh", methods=["POST"])
def ssh():
    host = request.form["host"]
    user = request.form["user"]
    password = request.form["password"]
    command = request.form["command"]
    workdir = request.form.get("workdir", "/home")
    # Save credentials to session
    session["host"] = host
    session["user"] = user
    session["password"] = password

    output = ""
    try:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(hostname=host, username=user, password=password)
        # Run command from specified working directory
        full_command = f"cd {workdir} && {command}"

        stdin, stdout, stderr = client.exec_command(full_command)
        output = stdout.read().decode() + stderr.read().decode()
        client.close()
        save_command(command)
    except Exception as e:
        output = f"SSH Error: {str(e)}"

    return render_template_string(TEMPLATE, sys_info=get_system_info(), ssh_output=output,commands=load_commands(),session=session)

@app.route("/clear_session")
def clear_session():
    session.clear()
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8888)
