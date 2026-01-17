# Quick Start Guide

Get the Network Monitor Dashboard running in **5 minutes** on your Raspberry Pi 5.

---

## Prerequisites

```bash
# Install system dependencies
sudo apt update
sudo apt install -y python3 python3-pip python3-venv arp-scan nmap nodejs npm
```

---

## Install & Run

### 1. Backend

```bash
cd backend

# Setup Python environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Download OUI database
chmod +x download_oui.sh
./download_oui.sh

# Run backend (requires sudo for arp-scan)
sudo python3 run.py
```

**Backend now running on** `http://localhost:8000`

---

### 2. Frontend (in new terminal)

```bash
cd frontend

# Install dependencies
npm install

# Create environment file
cp .env.example .env

# Run frontend
npm run dev
```

**Frontend now running on** `http://localhost:5173`

---

## Access Dashboard

Open browser: **http://localhost:5173**

Click **"Scan Network"** to discover devices.

---

## Test API

```bash
# Health check
curl http://localhost:8000/health

# Get devices
curl http://localhost:8000/devices

# Trigger scan
curl -X POST http://localhost:8000/devices/scan
```

---

## Production Deployment

### Backend (systemd service)

Create `/etc/systemd/system/network-monitor.service`:

```ini
[Unit]
Description=Network Monitor API
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/home/pi/network-monitor/backend
Environment="PATH=/home/pi/network-monitor/backend/venv/bin"
ExecStart=/home/pi/network-monitor/backend/venv/bin/python3 run.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable:
```bash
sudo systemctl daemon-reload
sudo systemctl enable network-monitor
sudo systemctl start network-monitor
```

### Frontend (nginx)

```bash
cd frontend
npm run build

# Install nginx
sudo apt install nginx

# Copy build to web root
sudo cp -r dist/* /var/www/html/

# Update API URL in build
# (Make sure .env has correct production URL before build)
```

Frontend accessible at: `http://raspberrypi.local/`

---

## Common Issues

**"Permission denied" on arp-scan:**
- Run with `sudo python3 run.py`

**"No devices found":**
- Check you're on the right network
- Verify arp-scan works: `sudo arp-scan -l`

**Frontend can't connect:**
- Verify backend is running: `curl http://localhost:8000/health`
- Check `.env` has correct `VITE_API_URL`

---

## Next Steps

- Review full README.md for detailed docs
- Customize scanning intervals in `backend/app/config.py`
- Set up systemd services for auto-start
- Review devices and risk scores

---

**You're now monitoring your network!**
