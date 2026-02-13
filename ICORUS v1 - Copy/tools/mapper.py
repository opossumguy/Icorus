import subprocess
import re
import socket
import json
import concurrent.futures

TOOL_META = {
    "name": "netmapper",
    "version": "1.5.1",
    "description": "25B Recon: Full MAC Visibility & Deep Fingerprinting."
}

# Expanded Vendor Map for 25B Lab Awareness
VENDORS = {
    "00:0C:29": "VMware", "00:50:56": "VMware", "B8:27:EB": "Raspberry Pi",
    "DC:A6:32": "Raspberry Pi", "00:15:5D": "Hyper-V", "D8:3A:DD": "Apple",
    "A4:77:33": "Google", "00:1A:11": "Google", "48:A1:95": "Intel/Dell",
    "28:80:23": "Netgear", "00:0A:EB": "TP-Link", "00:04:5A": "Cisco"
}

def probe_target(ip):
    """Deep service discovery and hostname resolution."""
    services, check_ports = [], {22: "SSH", 80: "Web", 443: "HTTPS", 445: "SMB", 8080: "Proxy"}
    try:
        hostname = socket.gethostbyaddr(ip)[0]
    except:
        hostname = "Unknown"
    for port, label in check_ports.items():
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.1)
            if s.connect_ex((ip, port)) == 0: services.append(label)
    return hostname, " / ".join(services) if services else "Silent Host"

def run(ctx, scan_range="192.168.4", **kwargs):
    # 1. THE SWEEP: Force ARP table refresh
    ips = [f"{scan_range}.{i}" for i in range(1, 255)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=50) as executor:
        executor.map(lambda ip: subprocess.run(["ping", "-n", "1", "-w", "100", ip], 
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL), ips)

    # 2. THE CAPTURE: Read ARP table for IP and MAC
    try:
        raw = subprocess.check_output(["arp", "-a"]).decode()
        matches = re.findall(r"(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})\s+([0-9a-fA-F-]{17})", raw)
        targets = [m for m in matches if m[0].startswith(scan_range)]
    except: return "ARP Polling Failed."

    current_scan = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
        future_to_ip = {executor.submit(probe_target, ip): (ip, mac) for ip, mac in targets}
        for future in concurrent.futures.as_completed(future_to_ip):
            ip, mac = future_to_ip[future]
            hostname, dev_type = future.result()
            mac_clean = mac.replace("-", ":").upper()
            vendor = VENDORS.get(mac_clean[:8], "Unknown")
            current_scan.append({"ip": ip, "mac": mac_clean, "name": hostname, "type": dev_type, "vendor": vendor})

    # Save to memory for Sentry baseline
    with open(ctx.folders["memories"] / "network_baseline.json", "w") as f:
        json.dump(current_scan, f, indent=4)

    # 3. TACTICAL UI
    results = [
        f"{ctx.C_BOLD}{ctx.C_YELL}--- 25B DEEP RECON REPORT ---{ctx.C_RESET}",
        f"{'IP ADDRESS'.ljust(15)} | {'MAC ADDRESS'.ljust(18)} | {'IDENTIFIED AS'}",
        f"{ctx.C_CYAN}{'━' * 90}{ctx.C_RESET}"
    ]

    for d in sorted(current_scan, key=lambda x: int(x['ip'].split('.')[-1])):
        results.append(f"{d['ip'].ljust(15)} | {d['mac'].ljust(18)} | {d['type']} ({d['vendor']})")

    # 4. 25B TACTICAL CHEATSHEET
    results.append(f"\n{ctx.C_BOLD}{ctx.C_WHITE}25B MAC PREFIX CHEATSHEET:{ctx.C_RESET}")
    results.append(f" {ctx.C_CYAN}•{ctx.C_RESET} 00:04:5A -> Cisco Gear")
    results.append(f" {ctx.C_CYAN}•{ctx.C_RESET} D8:3A:DD -> Apple (iPhone/Mac)")
    results.append(f" {ctx.C_CYAN}•{ctx.C_RESET} B8:27:EB -> Raspberry Pi")
    results.append(f" {ctx.C_CYAN}•{ctx.C_RESET} 00:0C:29 -> VMware Virtual")
    results.append(f" {ctx.C_CYAN}•{ctx.C_RESET} 48:A1:95 -> Intel/Dell Workstation")

    return "\n ".join(results)
