# Network Monitor Dashboard

A **FREE, self-hosted, open-source** network monitoring dashboard for Raspberry Pi 5. Discover devices on your local network, track their status, measure latency, assess risk scores, and receive alerts on new or suspicious devices.

**No paid APIs. No SaaS. No subscriptions.**

---

## Features

- **Auto Device Discovery**: Automatically scans and discovers all devices on your local network
- **Real-time Monitoring**: Track device online/offline status, latency, and bandwidth usage
- **Risk Scoring**: Logic-based risk assessment for each device based on open ports and device type
- **Event History**: Complete timeline of network changes (devices joining/leaving)
- **Alerts**: Toast notifications for new devices and high-risk detections
- **Dark Dashboard UI**: Professional dark-themed interface built with React + Tailwind CSS
- **Fully Offline**: Runs completely offline without any external dependencies

---

## Tech Stack

### Backend
- **Python 3** with FastAPI
- **SQLite** for persistence
- **asyncio** for async operations

### Network Scanning
- **arp-scan** for device discovery
- **nmap** for port scanning
- **ping** for latency measurement
- **/proc/net/dev** for bandwidth tracking
- **Local OUI database** for MAC vendor lookup (no API calls)

### Frontend
- **React** (Vite)
- **Tailwind CSS** for styling
- **REST API** consumption

### OS
- Raspberry Pi OS / Debian Linux
- Also works on Ubuntu, Arch, etc.

---

## Architecture

```
network-monitor/
├── backend/
│   ├── app/
│   │   ├── scanner/        # Network scanning modules
│   │   ├── risk/           # Risk scoring engine
│   │   ├── api/            # FastAPI endpoints
│   │   ├── services/       # Business logic
│   │   ├── database.py     # SQLite operations
│   │   ├── config.py       # Configuration
│   │   └── main.py         # FastAPI app
│   ├── data/
│   │   └── oui.txt         # IEEE OUI database
│   ├── requirements.txt
│   └── run.py
├── frontend/
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── services/       # API client
│   │   └── utils/          # Utilities
│   └── package.json
└── README.md
```

---

## Installation

### Prerequisites

**On Raspberry Pi 5 (or any Debian/Ubuntu system):**

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install required packages
sudo apt install -y python3 python3-pip python3-venv
sudo apt install -y arp-scan nmap curl

# Install Node.js (for frontend)
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt install -y nodejs
```

---

## Setup

### 1. Clone/Download Project

```bash
cd /home/pi  # or wherever you want
# If you have the project files, navigate to them
cd network-monitor
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# Download OUI database (MAC vendor lookup)
chmod +x download_oui.sh
./download_oui.sh

# Initialize database (will be created automatically on first run)
```

### 3. Frontend Setup

```bash
cd ../frontend

# Install npm dependencies
npm install

# Build for production (optional, for deployment)
npm run build
```

---

## Running the Application

### Development Mode

**Terminal 1 - Backend:**
```bash
cd backend
source venv/bin/activate
sudo python3 run.py  # Requires sudo for arp-scan
```

The backend runs on `http://localhost:8000`

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

The frontend runs on `http://localhost:5173`

### Production Mode

**Backend (with systemd):**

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

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable network-monitor
sudo systemctl start network-monitor
```

**Frontend (static build with nginx):**

```bash
cd frontend
npm run build

# Copy dist/ to nginx web root
sudo cp -r dist/* /var/www/html/
```

---

## Configuration

### Backend Configuration

Edit `backend/app/config.py` to customize:

```python
# Scanning intervals (seconds)
SCAN_INTERVAL = 30  # How often to scan network

# Subnet (auto-detected if not specified)
SUBNET = "192.168.1.0/24"  # Your network subnet

# Risk scoring
RISKY_PORTS = [21, 22, 23, 25, 135, 139, 445, 3389, 5900]

# New device threshold (hours)
NEW_DEVICE_THRESHOLD_HOURS = 1
```

### Frontend Configuration

Create `frontend/.env`:

```env
VITE_API_URL=http://localhost:8000
```

For production on same host:
```env
VITE_API_URL=http://raspberrypi.local:8000
```

---

## API Endpoints

### Devices
- `GET /devices` - Get all devices
- `GET /devices/{id}` - Get device by ID
- `POST /devices/scan` - Trigger network scan

### Events
- `GET /events` - Get recent events
- `GET /events/device/{id}` - Get events for specific device

### Alerts
- `GET /alerts` - Get alerts (filter by acknowledged status)
- `POST /alerts/{id}/acknowledge` - Acknowledge alert

### Health
- `GET /` - API root
- `GET /health` - Health check

---

## Networking Concepts Explained

### ARP Scanning
- Uses Address Resolution Protocol to discover devices on the local network
- Broadcasts ARP requests and collects responses
- Faster than ping sweeps, sees all layer-2 devices

### Port Scanning
- Uses `nmap` to check which TCP/UDP ports are open on devices
- Helps identify services running on each device
- Used for risk assessment (e.g., Telnet on port 23 = risky)

### Risk Scoring Logic

Each device receives a risk score (0-100) based on:

1. **Base score**: 20 points
2. **Open risky ports**: +10 per risky port (Telnet, FTP, RDP, etc.)
3. **Too many open ports**: +15 if >10 ports open
4. **IoT device**: +20 (IoT devices are often less secure)
5. **Newly discovered**: +30 (unknown devices need investigation)
6. **Specific risky protocols**:
   - Telnet (unencrypted): +15
   - FTP (unencrypted): +10
   - RDP exposed: +10

**Risk Levels:**
- **LOW**: 0-39
- **MEDIUM**: 40-69
- **HIGH**: 70-100

### MAC Vendor Lookup
- Uses IEEE OUI (Organizationally Unique Identifier) database
- First 3 octets of MAC address identify manufacturer
- Completely offline (downloaded database)

---

## Troubleshooting

### "arp-scan not found"
```bash
sudo apt install arp-scan
```

### "nmap not found"
```bash
sudo apt install nmap
```

### "Permission denied" on arp-scan
- Run backend with `sudo`: `sudo python3 run.py`
- Or configure capabilities (advanced):
  ```bash
  sudo setcap cap_net_raw+ep /usr/bin/arp-scan
  ```

### Frontend can't connect to backend
- Check backend is running: `curl http://localhost:8000/health`
- Check CORS settings in `backend/app/config.py`
- Verify `VITE_API_URL` in frontend `.env`

### No devices found
- Verify network interface is correct (auto-detected)
- Check subnet in config matches your network
- Ensure arp-scan has permissions
- Try manual scan: `sudo arp-scan -l`

---

## Security Notes

**This tool requires root/sudo privileges** because:
- ARP scanning requires raw socket access
- Network interface manipulation needs elevated permissions

**Best practices:**
- Run only on trusted local networks
- Don't expose backend API to internet
- Use firewall rules to restrict access
- Review devices regularly

---

## Performance

**Tested on Raspberry Pi 5 (8GB):**
- Scans ~50 devices in <10 seconds
- Memory usage: ~150MB backend + ~200MB frontend
- CPU usage: <5% idle, <20% during scan
- SQLite database: ~1MB for 100 devices with history

**Scalability:**
- Supports up to 254 devices (single subnet)
- For larger networks, increase scan intervals
- Port scanning is the slowest operation (limit to top 100 ports)

---

## Roadmap / Future Enhancements

- [ ] Multi-subnet support
- [ ] Per-device bandwidth tracking (requires eBPF or ntopng integration)
- [ ] Notification webhooks (Slack, Discord, etc.)
- [ ] Device grouping and tagging
- [ ] Historical graphs (latency, bandwidth over time)
- [ ] Network topology visualization
- [ ] DHCP lease correlation
- [ ] Optional InfluxDB support for time-series data

---

## Contributing

This is a portfolio/personal project. Feel free to fork and customize for your needs.

---

## License

MIT License - Use freely for personal and commercial projects.

---

## Credits

**Built with:**
- [FastAPI](https://fastapi.tiangolo.com/)
- [React](https://react.dev/)
- [Tailwind CSS](https://tailwindcss.com/)
- [arp-scan](https://github.com/royhills/arp-scan)
- [nmap](https://nmap.org/)
- [IEEE OUI Database](http://standards-oui.ieee.org/)

---

## Support

This is a **FREE, open-source** project with no support obligations.

For issues or questions, review the Troubleshooting section above.

---

**Network Monitor Dashboard** - Serious networking for serious engineers.
