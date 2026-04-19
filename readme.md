# Mini Bank – Deployment & Features Guide (Running as root)

⚠️ **Warning** ⚠️
This setup runs the application **as root**. This is fine for demos, labs, and learning, but **not recommended for production**. Use a dedicated service user and proper hardening for real deployments.

---

## Overview

Mini Bank is a minimal online banking demo built with:

- **Flask** (Python backend)
- **SQLite** (single-file database)
- **Bootstrap 5** (UI)
- **Chart.js** (balance-over-time charts)
- **Nginx** (reverse proxy)
- **Gunicorn** (application server)

__Features:__

- User login/logout
- View own balance
- Transfer money between users
- Transaction history
- Balance-over-time chart
- Fintech-style UI with dark mode

---

## In App Screenshot

![Screenshot](/images/screenshot.png)

## Architecture Overview

```mermaid
flowchart LR
    subgraph Browser["User Browser"]
        UI["HTML / CSS\n(Bootstrap, Theme.css)"]
        JS["JavaScript\n(theme.js, balance_chart.js)"]
        Charts["Charts\n(Chart.js)"]
    end

    subgraph Nginx["Nginx (Reverse Proxy)"]
        NginxHTTP["Port 80"]
    end

    subgraph App["Flask Application"]
        Gunicorn["Gunicorn"]
        Flask["Flask App\n(app.py)"]
        Templates["Jinja Templates\n(base.html, account.html, login.html)"]
        Static["Static Files\n(css/, js/, favicon)"]
    end

    subgraph DB["Database"]
        SQLite["SQLite\n(bank.db)"]
    end

    Browser -->|HTTP| NginxHTTP
    NginxHTTP -->|Proxy| Gunicorn
    Gunicorn --> Flask

    Flask --> Templates
    Flask --> SQLite
    Flask --> Static

    Templates --> UI
    Static --> JS
    JS --> Charts
```

---

## Requirements

Tested on:

- Debian 11+

Packages:

- python3
- python3-venv
- python3-pip
- nginx
- sqlite3

---

## Installation Path

The application is installed in:

```
/opt/minibank
```

---

## Install System Packages

```bash
apt update && apt upgrade -y
apt install -y python3 python3-venv python3-pip nginx sqlite3
```

---

## Create Application Directory

```bash
mkdir -p /opt/minibank
cd /opt/minibank
```

---

## Deploy files

Download or git clone the webapp files and setup scripts into the `/opt/minibank` directory.

## Setup Python Virtual Environment

Execute the `setup_venv.sh` script once in the `/opt/minibank` directory.

---

## Application Files

Expected structure:

```
/opt/minibank/
├── app.py
├── bank.db
├── venv/
└── static/
    ├── css/
    |   └── theme.css
    └──  js/
        ├── balance_chart.js
        └── theme.js
└── templates/
    ├── base.html
    ├── login.html
    └── account.html
```

---

## Initialize the Database

Execute the `init_db.sh` script once in the `/opt/minibank` directory.

---

## Manual Test (Important)

Before systemd, verify manually:

```bash
/opt/minibank/venv/bin/gunicorn --bind 127.0.0.1:5000 app:app
```

Open:
```
http://SERVER_IP:5000
```

---

## Install systemd Service (root)

Create service:

```bash
nano /etc/systemd/system/minibank.service
```

```ini
[Unit]
Description=Mini Bank Flask App
After=network.target

[Service]
User=root
Group=root
WorkingDirectory=/opt/minibank
ExecStart=/opt/minibank/venv/bin/gunicorn     --workers 2     --bind 127.0.0.1:5000 app:app
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
systemctl daemon-reload
systemctl enable minibank
systemctl start minibank
systemctl status minibank
```

---

## Configure nginx Reverse Proxy

```bash
nano /etc/nginx/sites-available/minibank
```

```nginx
server {
    listen 80;
    server_name _;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

```bash
ln -s /etc/nginx/sites-available/minibank /etc/nginx/sites-enabled/
nginx -t
systemctl reload nginx
```

---

## Disclaimer

This project is for **educational purposes only**.  
It does **not** implement real banking security.
