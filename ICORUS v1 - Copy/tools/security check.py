import subprocess
import platform

TOOL_META = {
    "name": "secure",
    "version": "1.0.0",
    "description": "Scans for open ports and firewall status",
    "entrypoint": "run"
}

def run(ctx, **kwargs):
    C_CYAN, C_YELL, C_GREEN, C_RED, C_RESET = "\033[96m", "\033[93m", "\033[92m", "\033[91m", "\033[0m"
    C_BOLD, C_WHITE = "\033[1m", "\033[97m"
    L_DIV = f"{C_CYAN}{'━' * 50}{C_RESET}"
    
    results = [f"{C_BOLD}{C_YELL}--- ICORUS SECURITY AUDIT ---{C_RESET}"]

    # 1. Check Windows Firewall Status
    try:
        fw_cmd = "netsh advfirewall show allprofiles state"
        fw_out = subprocess.check_output(fw_cmd, shell=True).decode()
        is_on = "ON" in fw_out.upper()
        fw_color = C_GREEN if is_on else C_RED
        results.append(f"{C_CYAN}FIREWALL:{C_RESET} {fw_color}{'ACTIVE' if is_on else 'DISABLED'}{C_RESET}")
    except:
        results.append(f"{C_CYAN}FIREWALL:{C_RESET} {C_RED}UNKNOWN{C_RESET}")

    results.append(L_DIV)
    results.append(f"{C_BOLD}{C_WHITE}OPEN LISTENING PORTS (TCP):{C_RESET}")

    # 2. Check for Listening Ports (Looking for potential backdoors)
    try:
        # 'findstr LISTENING' filters for active listeners
        net_cmd = "netstat -ano | findstr LISTENING"
        net_out = subprocess.check_output(net_cmd, shell=True).decode().splitlines()
        
        # We only want a few unique ones to keep the UI clean
        seen_ports = set()
        for line in net_out[:10]:
            parts = line.split()
            if len(parts) > 1:
                port = parts[1].split(':')[-1]
                if port not in seen_ports:
                    results.append(f" {C_CYAN}•{C_RESET} Port {C_WHITE}{port.ljust(6)}{C_RESET} -> {C_GREEN}LISTENING{C_RESET}")
                    seen_ports.add(port)
    except:
        results.append(f" {C_RED}Error polling network stack.{C_RESET}")

    # 3. Advisory
    results.append(L_DIV)
    if not is_on:
        results.append(f"{C_RED}WARNING: Your system is exposed. Enable Firewall.{C_RESET}")
    else:
        results.append(f"{C_GREEN}STATUS: Network perimeter stable.{C_RESET}")

    return "\n ".join(results)
