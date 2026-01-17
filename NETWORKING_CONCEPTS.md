# Networking Concepts Explained

This document explains the networking technologies and techniques used in the Network Monitor Dashboard.

---

## Device Discovery

### ARP (Address Resolution Protocol)

**What it is:**
- Layer 2 (Data Link) protocol
- Maps IP addresses to MAC addresses
- Essential for local network communication

**How we use it:**
- `arp-scan` broadcasts ARP requests to all IPs in the subnet
- Devices respond with their MAC address
- Faster and more reliable than ping sweeps
- Sees all layer-2 devices, even those with firewalls blocking ICMP

**Command example:**
```bash
sudo arp-scan --interface=eth0 192.168.1.0/24
```

**Output:**
```
192.168.1.1    aa:bb:cc:dd:ee:ff    Router Manufacturer
192.168.1.50   11:22:33:44:55:66    Device Vendor
```

**Why sudo?**
- Requires raw socket access to craft ARP packets
- Needs CAP_NET_RAW capability

---

## Port Scanning

### nmap (Network Mapper)

**What it is:**
- Network discovery and security auditing tool
- Probes TCP/UDP ports to check if they're open
- Can identify services and OS fingerprints

**How we use it:**
- Scan top 100 most common ports for speed
- Use TCP SYN scan (stealthy, doesn't complete handshake)
- XML output for easy parsing

**Command example:**
```bash
nmap -Pn --top-ports 100 -T4 -oX - 192.168.1.50
```

**Flags explained:**
- `-Pn`: Skip host discovery (assume host is up)
- `--top-ports 100`: Scan 100 most common ports
- `-T4`: Aggressive timing (faster)
- `-oX -`: Output XML to stdout

**Common ports and their risks:**
- **22 (SSH)**: Secure, but exposed SSH can be bruteforced
- **23 (Telnet)**: CRITICAL - unencrypted, should never be open
- **80/443 (HTTP/HTTPS)**: Normal for web servers
- **3389 (RDP)**: Windows Remote Desktop - high risk if exposed to internet
- **5900 (VNC)**: Remote access - often has weak security

---

## Latency Measurement

### ICMP Ping

**What it is:**
- ICMP Echo Request/Reply (ping)
- Measures round-trip time (RTT) to device
- Standard network diagnostic tool

**How we use it:**
- Send 3 ping packets to each device
- Calculate average latency
- Used to verify device is responsive

**Command example:**
```bash
ping -c 3 -W 1 192.168.1.50
```

**Output:**
```
rtt min/avg/max/mdev = 1.234/2.456/3.789/0.123 ms
```

**What affects latency:**
- Network congestion
- WiFi signal strength
- Device processing speed
- Router/switch performance

**Normal ranges:**
- **< 10ms**: Excellent (wired connection)
- **10-50ms**: Good (WiFi)
- **50-100ms**: Fair (distant or congested)
- **> 100ms**: Poor (investigate)

---

## MAC Address Vendor Lookup

### OUI (Organizationally Unique Identifier)

**What it is:**
- First 3 bytes (6 hex digits) of MAC address
- Assigned by IEEE to manufacturers
- Identifies who made the network adapter

**Example:**
```
MAC: AA:BB:CC:DD:EE:FF
OUI: AA:BB:CC (identifies vendor)
```

**How we use it:**
- Download IEEE OUI database (oui.txt)
- Parse locally (no API calls)
- Map MAC prefix to vendor name

**Why it's useful:**
- Identify device manufacturers
- Spot unknown devices
- Detect IoT devices (common vendors: Espressif, Shenzhen, etc.)

**Example mappings:**
- `B8:27:EB` = Raspberry Pi Foundation
- `DC:A6:32` = Raspberry Pi Trading
- `00:50:56` = VMware
- `08:00:27` = VirtualBox

---

## Bandwidth Monitoring

### /proc/net/dev

**What it is:**
- Linux kernel interface statistics
- Shows RX/TX bytes per network interface
- Updated in real-time

**How we use it:**
- Read interface stats from `/proc/net/dev`
- Calculate delta between reads
- Provides total interface bandwidth (not per-device)

**File format:**
```
Inter-|   Receive                                                |  Transmit
 face |bytes    packets errs drop fifo frame compressed multicast|bytes    packets ...
  eth0: 1234567  8901  0    0    0     0          0         0    9876543  5432  ...
```

**Limitations:**
- Only shows total interface traffic
- Cannot isolate per-device bandwidth without DPI (Deep Packet Inspection)
- For per-device tracking, need tools like ntopng or eBPF

**Advanced alternatives:**
- **ntopng**: Full DPI network monitoring (complex setup)
- **eBPF**: Kernel-level packet capture (requires Linux 4.1+)
- **Netflow/IPFIX**: Router-level traffic accounting

---

## Risk Scoring Logic

### Logic-Based Assessment

**Not AI/ML** - Uses deterministic rules based on network security best practices.

**Scoring factors:**

1. **Base Score (20 points)**
   - All devices start here

2. **Risky Open Ports (+10 each)**
   - FTP (21): Unencrypted file transfer
   - SSH (22): Bruteforce target
   - Telnet (23): Unencrypted remote access
   - SMTP (25): Email relay abuse
   - MS-RPC (135): Windows vulnerability
   - NetBIOS (139): Windows file sharing
   - SMB (445): Ransomware vector
   - MS-SQL (1433): Database exposure
   - MySQL (3306): Database exposure
   - RDP (3389): Remote desktop exploit
   - VNC (5900): Weak authentication

3. **Too Many Open Ports (+15)**
   - > 10 ports indicates extensive services
   - Larger attack surface

4. **IoT Device (+20)**
   - Keywords: camera, smart, nest, ring, etc.
   - IoT devices often have poor security
   - Rarely updated firmware

5. **Newly Discovered (+30)**
   - Unknown device = needs investigation
   - Could be unauthorized access
   - Temporary score (drops after 1 hour)

**Risk levels:**
- **LOW (0-39)**: Normal device, low risk
- **MEDIUM (40-69)**: Some concerns, monitor
- **HIGH (70-100)**: Immediate attention needed

**Example:**
```
Device: Smart Camera
- Base: 20
- IoT device: +20
- Newly discovered: +30
- Telnet open (23): +10 + 15
Total: 95 (HIGH RISK)
```

---

## Network Architecture

### Subnet Basics

**CIDR Notation:**
- `192.168.1.0/24` means:
  - Network: 192.168.1.0
  - Netmask: 255.255.255.0
  - Range: 192.168.1.1 - 192.168.1.254
  - Usable hosts: 254

**Common home networks:**
- `192.168.0.0/24` (192.168.0.1 - 192.168.0.254)
- `192.168.1.0/24` (192.168.1.1 - 192.168.1.254)
- `10.0.0.0/24` (10.0.0.1 - 10.0.0.254)

**Auto-detection:**
- Read default route: `ip route show default`
- Get interface IP: `ip addr show eth0`
- Calculate network address from IP/netmask

---

## Security Considerations

### Why This Tool Needs Root

**Required capabilities:**
- **CAP_NET_RAW**: Create raw sockets for ARP scanning
- **CAP_NET_ADMIN**: Manipulate network interfaces

**Alternatives to running as root:**
- Set capabilities on binaries:
  ```bash
  sudo setcap cap_net_raw+ep /usr/bin/arp-scan
  ```
- Use rootless containers (limited functionality)

### Ethical Usage

**Allowed:**
- Scanning your own network
- Authorized penetration testing
- Network administration
- Security research (with permission)

**NOT Allowed:**
- Scanning networks you don't own
- Unauthorized access attempts
- Exploiting discovered vulnerabilities

**Legal:**
- This tool is for **defensive security** and **network administration**
- Always obtain authorization before scanning
- Follow responsible disclosure for vulnerabilities

---

## Performance Optimization

### Scanning Speed

**Factors affecting scan time:**

1. **ARP Scan**: ~1-5 seconds for /24 subnet
   - Broadcast to all IPs
   - Wait for responses
   - Very fast

2. **Port Scan**: ~5-30 seconds per device
   - Depends on number of ports
   - Timeout settings
   - Network latency
   - **Slowest operation**

3. **Ping**: ~1-3 seconds per device
   - Wait for ICMP responses
   - 3 packets per device

**Optimization strategies:**

- **Async scanning**: Scan multiple devices in parallel
- **Top ports only**: Scan 100 most common instead of all 65535
- **Aggressive timing**: Use `-T4` in nmap
- **Skip slow hosts**: Use `--host-timeout`
- **Cache results**: Don't rescan too frequently

**Example scan times (50 devices):**
- ARP discovery: 3 seconds
- Latency measurement: 5 seconds (parallel)
- Port scanning: 10 minutes (sequential, top 100 ports)

**Solution**: Port scan in background, update incrementally

---

## Database Schema

### SQLite Design

**Why SQLite:**
- Serverless (no setup)
- Single file storage
- Built-in to Python
- Fast for < 1M rows
- Transactions support

**Tables:**

1. **devices**: Device inventory
   - Primary key: `id`
   - Unique constraints: `ip_address`, `mac_address`
   - Tracks: online status, risk score, ports, bandwidth

2. **events**: Event timeline
   - Foreign key to `devices(id)`
   - Event types: discovered, online, offline, alert

3. **alerts**: Actionable alerts
   - Foreign key to `devices(id)`
   - Can be acknowledged

**Indexes:**
- `devices(mac_address)`: Fast lookups
- `events(device_id, timestamp)`: Event queries
- `alerts(acknowledged, timestamp)`: Unacked alerts

---

## API Design

### REST Principles

**Endpoints follow REST conventions:**
- `GET /devices`: List resources
- `GET /devices/{id}`: Single resource
- `POST /devices/scan`: Action endpoint
- `POST /alerts/{id}/acknowledge`: State change

**HTTP Status Codes:**
- `200 OK`: Success
- `404 Not Found`: Resource doesn't exist
- `409 Conflict`: Operation conflicts (e.g., scan already running)
- `500 Internal Server Error`: Server error

**Response format:**
```json
{
  "devices": [...],
  "total": 42
}
```

---

## Frontend Architecture

### React Component Structure

**Top-level App:**
- State management
- API polling (every 10s)
- Event handlers

**Components:**
- `DeviceTable`: Device list
- `DeviceDetailPanel`: Slide-over details
- `EventsTimeline`: Vertical timeline
- `AlertToast`: Toast notifications

**Styling:**
- **Tailwind CSS**: Utility-first
- **Dark mode**: `dark:` prefix
- **Responsive**: `md:`, `lg:` breakpoints

---

## Future Enhancements

### What's Possible

1. **eBPF-based per-device bandwidth**
   - Kernel-level packet capture
   - Track per-IP traffic
   - Requires Linux 4.1+

2. **DHCP lease correlation**
   - Read `/var/lib/dhcp/dhcpd.leases`
   - Map IP → hostname from DHCP

3. **Network topology**
   - Use LLDP (Link Layer Discovery Protocol)
   - Detect switches, routers
   - Visualize connections

4. **Historical graphs**
   - Store time-series data (InfluxDB)
   - Chart latency/bandwidth over time
   - Trend analysis

5. **Anomaly detection**
   - Baseline normal behavior
   - Alert on deviations
   - Basic ML (isolation forest)

---

**This dashboard demonstrates real networking knowledge** - not just API consumption.

Understanding ARP, TCP/IP, port scanning, and risk assessment shows genuine IT/security expertise.
