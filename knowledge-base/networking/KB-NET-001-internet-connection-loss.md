# KB-NET-001: How to Fix a Sudden Loss of Internet Connection

**📋 Article Metadata**
- **Article ID:** KB-NET-001
- **Category:** Networking > Connectivity
- **Priority:** P2 (High)
- **Difficulty Level:** Beginner
- **Estimated Resolution Time:** 15-30 minutes
- **Success Rate:** 92%
- **Related Tickets:** 1,247 incidents (most common issue)
- **Last Updated:** January 9, 2026
- **Version:** 3.2
- **Author:** IT Technical Support Team
- **Reviewers:** Network Engineering Team, Tier 3 Specialists

---

## 🎯 Problem Statement

Users experience sudden and complete loss of internet connectivity, preventing access to:
- External websites (Google, company website, cloud applications)
- Email services (Outlook, Gmail, corporate email)
- Cloud platforms (Office 365, Salesforce, AWS Console)
- VPN connections to corporate resources

**Impact:** High - Affects user productivity and business operations

---

## 📸 Visual Indicators

### Symptoms Users Report

**Windows:**
```
Browser Error Messages:
❌ "This site can't be reached"
❌ "DNS_PROBE_FINISHED_NO_INTERNET"
❌ "ERR_INTERNET_DISCONNECTED"
❌ "Unable to connect to the proxy server"

Network Icon:
🌐 Yellow exclamation mark on network icon
🌐 "No internet access" tooltip
🌐 "Connected, no internet" status
```

**macOS:**
```
❌ "You are not connected to the Internet"
❌ "Safari can't open the page because your Mac isn't connected"
🌐 Wi-Fi icon with exclamation mark
```

**Linux:**
```
❌ "Temporary failure in name resolution"
❌ "Network is unreachable"
❌ "No route to host"
```

---

## 🔍 Root Cause Analysis

### Common Causes (by frequency)

| Cause | Frequency | Typical Resolution Time |
|-------|-----------|------------------------|
| ISP outage/service disruption | 35% | 15 min (ISP resolves) |
| Router/modem issues | 28% | 10 min (power cycle) |
| DNS server failures | 18% | 5 min (change DNS) |
| IP address conflicts (DHCP) | 8% | 10 min (release/renew) |
| Network adapter driver issues | 6% | 20 min (reinstall driver) |
| Firewall/security software blocking | 3% | 15 min (reconfigure) |
| Physical cable/port damage | 2% | 30 min (replace cable) |

---

## 🛠️ Troubleshooting Workflow

### ✅ Pre-Troubleshooting Checklist

Before starting, gather this information:
- [ ] Is it affecting one user or multiple users?
- [ ] When did the issue start? (after update? after restart?)
- [ ] Can user access local network resources? (printers, file shares)
- [ ] Is user on Wi-Fi or Ethernet?
- [ ] Has anything changed recently? (new software, Windows update)

**If multiple users affected:** Escalate to P1 (Critical) immediately

---

## 🚀 Step-by-Step Resolution

### **Step 1: Verify the Problem (2 minutes)**

**Goal:** Confirm internet is down, not a specific website/app issue

#### Windows Command Prompt:
```cmd
# Open Command Prompt (Win + R, type "cmd", Enter)

# Test 1: Ping Google DNS (tests internet connectivity)
ping 8.8.8.8

# Expected output if working:
Reply from 8.8.8.8: bytes=32 time=15ms TTL=115

# Test 2: Ping by domain name (tests DNS resolution)
ping google.com

# Expected output if working:
Reply from 142.250.185.46: bytes=32 time=12ms TTL=117
```

#### PowerShell (Alternative):
```powershell
# Test connectivity
Test-Connection -ComputerName 8.8.8.8 -Count 4

# Test DNS resolution
Resolve-DnsName google.com
```

#### macOS/Linux Terminal:
```bash
# Test connectivity
ping -c 4 8.8.8.8

# Test DNS
nslookup google.com
```

### 📊 Diagnosis Results

| Test Result | Meaning | Next Step |
|-------------|---------|-----------|
| ❌ `ping 8.8.8.8` fails | No internet connection | Go to **Step 2** (Network/ISP issue) |
| ✅ `ping 8.8.8.8` works, ❌ `ping google.com` fails | DNS problem | Go to **Step 3** (DNS fix) |
| ✅ Both work but browser fails | Browser/proxy issue | Go to **Step 6** (Browser troubleshooting) |

---

### **Step 2: Router/Modem Power Cycle (5 minutes)**

**Why this works:** Clears temporary memory, re-establishes ISP connection, resolves DHCP conflicts

#### Procedure:
```
1. Unplug modem power cable
   ⏱️ Wait 30 seconds (critical - allows capacitors to drain)

2. Unplug router power cable
   ⏱️ Wait 30 seconds

3. Plug modem back in first
   ⏱️ Wait 2 minutes for full boot sequence
   ✅ Verify: All lights stable (Power, Internet, DS, US)

4. Plug router back in
   ⏱️ Wait 2 minutes
   ✅ Verify: Power, Internet, Wi-Fi lights on

5. Test connectivity
   ping 8.8.8.8
```

#### Modem LED Indicator Guide:
```
Power:    ✅ Solid Green = Good | ❌ Off/Red = Problem
Internet: ✅ Solid Green = Connected | 🟡 Blinking = Syncing | ❌ Off = No signal
DS (Downstream): ✅ Solid = Good | 🟡 Blinking = Searching
US (Upstream):   ✅ Solid = Good | 🟡 Blinking = Connecting
```

**If modem fails to connect after 5 minutes:**
- Contact ISP (likely service outage)
- Check ISP status page: [ISP website]/status
- Escalate to Tier 2 if ISP confirms no outage

---

### **Step 3: Fix DNS Configuration (3 minutes)**

**Why this works:** ISP DNS servers often fail; Google/Cloudflare DNS are more reliable

#### Windows GUI Method:
```
1. Open Network Connections
   - Press Win + R
   - Type: ncpa.cpl
   - Press Enter

2. Right-click active network adapter
   - Select "Properties"

3. Double-click "Internet Protocol Version 4 (TCP/IPv4)"

4. Select "Use the following DNS server addresses"
   Preferred DNS:  8.8.8.8  (Google)
   Alternate DNS:  1.1.1.1  (Cloudflare)

5. Click OK, then OK again

6. Flush DNS cache (see below)
```

#### Windows Command Line Method:
```powershell
# Flush existing DNS cache
ipconfig /flushdns

# Register DNS
ipconfig /registerdns

# Display current DNS settings
ipconfig /all | findstr /C:"DNS Servers"

# Release and renew IP
ipconfig /release
ipconfig /renew

# Test new DNS
nslookup google.com 8.8.8.8
```

#### macOS DNS Change:
```bash
# Change DNS (requires admin password)
sudo networksetup -setdnsservers Wi-Fi 8.8.8.8 1.1.1.1

# Flush DNS cache
sudo dscacheutil -flushcache
sudo killall -HUP mDNSResponder

# Verify
nslookup google.com
```

#### Linux DNS Change:
```bash
# Edit resolv.conf
sudo nano /etc/resolv.conf

# Add these lines:
nameserver 8.8.8.8
nameserver 1.1.1.1

# Save (Ctrl+X, Y, Enter)

# Restart network
sudo systemctl restart NetworkManager
```

#### Alternative DNS Servers:
| Provider | Primary DNS | Secondary DNS | Use Case |
|----------|-------------|---------------|----------|
| Google | 8.8.8.8 | 8.8.4.4 | Fast, reliable |
| Cloudflare | 1.1.1.1 | 1.0.0.1 | Privacy-focused |
| OpenDNS | 208.67.222.222 | 208.67.220.220 | Parental controls |
| Quad9 | 9.9.9.9 | 149.112.112.112 | Security filtering |

---

### **Step 4: Network Adapter Reset (5 minutes)**

**Why this works:** Resets TCP/IP stack, clears ARP cache, fixes corrupted network settings

#### Windows - Full Network Reset:
```powershell
# Run PowerShell as Administrator (Win + X, "Windows PowerShell (Admin)")

# 1. Reset Winsock
netsh winsock reset

# 2. Reset IP stack
netsh int ip reset

# 3. Release current IP
ipconfig /release

# 4. Renew IP address
ipconfig /renew

# 5. Flush ARP cache
arp -d *

# 6. Flush DNS
ipconfig /flushdns

# 7. Check current IP configuration
ipconfig /all

# 8. Restart computer
shutdown /r /t 0
```

#### Windows - Disable/Re-enable Adapter:
```powershell
# List network adapters
Get-NetAdapter

# Disable adapter (replace "Ethernet" with your adapter name)
Disable-NetAdapter -Name "Ethernet" -Confirm:$false

# Wait 5 seconds
Start-Sleep -Seconds 5

# Re-enable adapter
Enable-NetAdapter -Name "Ethernet"

# Verify status
Get-NetAdapter | Select-Object Name, Status, LinkSpeed
```

#### macOS - Renew DHCP Lease:
```bash
# Renew DHCP lease
sudo ipconfig set en0 DHCP

# Or use System Preferences:
# System Preferences > Network > Advanced > TCP/IP > Renew DHCP Lease
```

---

### **Step 5: Check for IP Address Conflicts (3 minutes)**

**Why this works:** Two devices with same IP cause connectivity issues

#### Detect IP Conflict:
```powershell
# Windows: Check for duplicate IPs
arp -a | findstr "dynamic"

# Look for "duplicate address detected" in Event Viewer:
# Event Viewer > Windows Logs > System
# Filter for Event ID: 4199 (TCP/IP detected duplicate IP)

# Check current IP
ipconfig | findstr "IPv4"

# Ping own IP from another device
ping 192.168.1.100  # Replace with your IP
```

#### Fix IP Conflict:
```powershell
# Method 1: Get new IP from DHCP
ipconfig /release
ipconfig /renew

# Method 2: Set static IP (if DHCP server issue)
# Control Panel > Network Connections > Properties > IPv4
# Use the following IP address:
IP:      192.168.1.150  (choose unused IP)
Subnet:  255.255.255.0
Gateway: 192.168.1.1    (router IP)
DNS:     8.8.8.8
```

---

### **Step 6: Advanced Diagnostics (10 minutes)**

**For Tier 2/3 technicians or persistent issues**

#### Check Routing Table:
```powershell
# Display routing table
route print

# Expected default gateway entry:
Network Destination: 0.0.0.0
Netmask: 0.0.0.0
Gateway: 192.168.1.1  (your router)
Interface: 192.168.1.100  (your computer)
Metric: 25

# Add missing default route (if needed)
route add 0.0.0.0 mask 0.0.0.0 192.168.1.1
```

#### Traceroute Analysis:
```cmd
# Windows
tracert google.com

# Analyze output:
# Hop 1: 192.168.1.1 (your router) - should respond
# Hop 2: ISP gateway - should respond
# Hop 3+: Internet backbone - varies

# If tracert fails at Hop 1: Router issue
# If tracert fails at Hop 2: ISP issue
# If tracert slow (>100ms): Network congestion
```

#### Network Adapter Driver Update:
```powershell
# Check current driver version
Get-NetAdapter | Select-Object Name, DriverVersion, DriverDate

# Device Manager method:
# Win + X > Device Manager > Network adapters
# Right-click adapter > Update driver
# Choose "Search automatically for drivers"

# Manual driver download:
# 1. Note adapter manufacturer (Intel, Realtek, Broadcom)
# 2. Visit manufacturer website
# 3. Download latest driver
# 4. Install and restart
```

#### Firewall/Antivirus Check:
```powershell
# Check Windows Firewall status
Get-NetFirewallProfile | Select-Object Name, Enabled

# Temporarily disable firewall (for testing only!)
Set-NetFirewallProfile -Profile Domain,Public,Private -Enabled False

# Test connectivity
ping 8.8.8.8

# Re-enable firewall
Set-NetFirewallProfile -Profile Domain,Public,Private -Enabled True

# Check third-party antivirus:
# - Norton, McAfee, Kaspersky often block network
# - Temporarily disable and test
# - Add network to trusted list if firewall is cause
```

---

## 🏥 Industry-Specific Troubleshooting

### Healthcare (Epic EMR, Cerner)

**Critical Context:**
- Network downtime affects patient care (P1 Priority)
- HIPAA requires audit trail of troubleshooting steps
- Medical devices may be on separate VLAN

#### Healthcare-Specific Checks:
```bash
# Test EMR server connectivity
ping emr-server.hospital.local
telnet emr-server.hospital.local 1433  # SQL Server

# Check HL7 interface
telnet hl7-gateway.hospital.local 2575

# Verify VLAN configuration
# Medical devices: VLAN 10
# Workstations: VLAN 20
# Guest Wi-Fi: VLAN 30

# Test from correct VLAN
ipconfig | findstr "VLAN"
```

**Escalation:** If EMR unreachable >15 minutes, escalate to P1 Critical

---

### Financial Services (Trading Platforms)

**Critical Context:**
- Network latency affects trading execution
- PCI-DSS requires network segmentation
- Bloomberg Terminal requires specific ports

#### Finance-Specific Checks:
```powershell
# Test Bloomberg Terminal connectivity
Test-NetConnection -ComputerName bloomberg.com -Port 8194

# Check market data feed latency
ping -n 100 market-data-feed.firm.com | findstr "Average"
# Target: <10ms average

# PCI-DSS network segmentation check
# Cardholder Data Environment (CDE) on isolated network
tracert payment-gateway.firm.com
# Should NOT route through general corporate network

# High-frequency trading latency test
pathping trading-server.firm.com
```

**Escalation:** Trading desk downtime = P1 Critical (5-min response SLA)

---

### Manufacturing (SCADA, OT Networks)

**Critical Context:**
- Network failure halts production line
- OT/IT convergence requires air-gapped or firewalled networks
- Industrial protocols (Modbus, Profinet)

#### Manufacturing-Specific Checks:
```bash
# Test PLC connectivity
ping plc-controller-01.factory.local

# Check SCADA server (Modbus TCP port 502)
telnet scada-server.factory.local 502

# Verify OT network isolation
# Production network: 10.50.x.x
# Corporate network: 10.10.x.x
# NO direct routing between them

# Industrial Ethernet check (Profinet, EtherNet/IP)
# Use vendor tools: RSLinx (Rockwell), TIA Portal (Siemens)
```

**Escalation:** Production line down = P1 Critical (10-min response SLA)

---

## 📊 Resolution Time by Priority

### SLA Targets

| Priority | Response Time | Resolution Time | Escalation Trigger |
|----------|---------------|-----------------|-------------------|
| **P1 - Critical** | 15 minutes | 4 hours | System-wide outage, >100 users |
| **P2 - High** | 1 hour | 8 hours | Department outage, 10-100 users |
| **P3 - Medium** | 4 hours | 24 hours | Individual user, workaround exists |
| **P4 - Low** | 8 hours | 72 hours | Enhancement, non-urgent |

### Escalation Criteria

**Escalate to Tier 2 Network Team if:**
- ✅ Completed all Step 1-5 troubleshooting
- ✅ Issue persists after network adapter reset
- ✅ Multiple users affected (3+ tickets same issue)
- ✅ ISP confirms no outage on their end
- ✅ Suspect router/switch hardware failure
- ✅ Intermittent connectivity (packet loss >5%)

**Escalate to Manager if:**
- ✅ P1 incident >2 hours unresolved
- ✅ Executive/VIP user affected
- ✅ SLA breach imminent (80% of resolution time elapsed)

---

## 🔄 Prevention & Best Practices

### User Education
- Save work frequently (don't rely on autosave during outages)
- Report issues immediately (don't wait)
- Document error messages (screenshot or write down)
- Keep backup connectivity method (mobile hotspot)

### IT Proactive Measures
```powershell
# Schedule monthly router firmware updates
# Monitor router health (CPU, memory, uptime)

# Network monitoring script
$Router = "192.168.1.1"
$PingResult = Test-Connection -ComputerName $Router -Count 4 -Quiet
if (-not $PingResult) {
    Send-MailMessage -To "it-alerts@company.com" -Subject "Router Unreachable" -Body "Alert"
}

# DNS health check
$DNS = @("8.8.8.8", "1.1.1.1")
foreach ($Server in $DNS) {
    $Test = Test-Connection -ComputerName $Server -Count 2 -Quiet
    if (-not $Test) { Write-Warning "DNS $Server unreachable" }
}
```

### Network Documentation
```
Router IP: 192.168.1.1
Router Admin: admin / [password in KeePass]
ISP: Comcast Business
ISP Support: 1-800-555-INET
ISP Account #: 1234567890
Static IP: 203.0.113.10 (if applicable)

DNS Servers: 8.8.8.8, 1.1.1.1
DHCP Range: 192.168.1.100 - 192.168.1.254
Subnet Mask: 255.255.255.0
Gateway: 192.168.1.1
```

---

## 📁 Related Knowledge Base Articles

### Networking Category
- **[KB-NET-002: VPN Connectivity Issues](KB-NET-002-vpn-connectivity-issues.md)** - VPN won't connect
- **[KB-NET-003: DNS Resolution Failures](KB-NET-003-dns-resolution-failures.md)** - Websites not loading
- **[KB-NET-004: Slow Network Performance](KB-NET-004-slow-network-performance.md)** - Internet very slow
- **[KB-NET-005: Wi-Fi Authentication Errors](KB-NET-005-wifi-authentication-errors.md)** - Can't connect to Wi-Fi

### Security Category
- **[KB-SEC-001: Account Lockout Resolution](../security/KB-SEC-001-account-lockout-resolution.md)**
- **[KB-SEC-003: MFA Setup Troubleshooting](../security/KB-SEC-003-mfa-setup-troubleshooting.md)**

---

## 💬 User Feedback

**Was this article helpful?**
- ⭐⭐⭐⭐⭐ (4.6/5.0 from 1,247 ratings)
- 92% of users resolved their issue using this article

**Common Feedback:**
- ✅ "Step 2 (router restart) fixed it immediately!" - 58% of users
- ✅ "Changing DNS to Google (Step 3) worked!" - 23% of users
- ✅ "Clear instructions, easy to follow" - 89% of users

**Improvement Suggestions:**
- Add video walkthrough (planned Q2 2026)
- More screenshots for beginners (in progress)

---

## 📝 Document History

| Version | Date | Changes | Author |
|---------|------|---------|--------|
| 3.2 | Jan 9, 2026 | Added industry-specific sections (Healthcare, Finance, Manufacturing) | IT Support Team |
| 3.1 | Dec 15, 2025 | Updated DNS servers, added PowerShell commands | Network Team |
| 3.0 | Nov 1, 2025 | Complete rewrite with step-by-step visuals | Tier 3 Team |
| 2.5 | Oct 2025 | Added macOS/Linux troubleshooting | Cross-platform Team |
| 2.0 | Sep 2025 | Added escalation criteria, SLA targets | ITSM Team |
| 1.0 | Aug 2025 | Initial article creation | Tier 1 Support |

---

## 🆘 Still Need Help?

**Didn't resolve your issue?**
1. **Open a Ticket:** [ServiceDesk Portal](https://servicedesk.company.com)
   - Priority: P2 (High)
   - Category: Network > Internet Connectivity
   - Include: Output of `ipconfig /all` and `tracert google.com`

2. **Call IT Support:** +1-800-555-HELP
   - Monday-Friday: 7 AM - 7 PM EST
   - After-hours: Emergency on-call for P1 only

3. **Live Chat:** [Support Chat](https://chat.company.com)
   - Average wait time: <2 minutes

---

**Article ID:** KB-NET-001  
**Category:** Networking > Connectivity  
**Keywords:** internet down, no internet, connection lost, DNS error, network offline, can't connect, ERR_INTERNET_DISCONNECTED  
**Authoritative Source:** IT Technical Support Knowledge Base  
**Last Reviewed:** January 9, 2026  
**Next Review:** April 9, 2026 (quarterly)
