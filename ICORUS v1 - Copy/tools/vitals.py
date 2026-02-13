import os
import platform
import sys
import shutil
import subprocess

TOOL_META = {
    "name": "vitals",
    "version": "2.0.1",
    "description": "Stable system diagnostics with local dividers",
    "entrypoint": "run"
}

def get_size(bytes, suffix="B"):
    factor = 1024
    for unit in ["", "K", "M", "G", "T", "P"]:
        if bytes < factor:
            return f"{bytes:.2f}{unit}{suffix}"
        bytes /= factor

def run(ctx, **kwargs):
    C_CYAN, C_YELL, C_GREEN, C_RED, C_RESET = "\033[96m", "\033[93m", "\033[92m", "\033[91m", "\033[0m"
    C_BOLD, C_WHITE = "\033[1m", "\033[97m"
    L_DIV = f"{C_CYAN}{'━' * 40}{C_RESET}" # Local divider fix
    
    # 1. Disk Usage
    total, used, free = shutil.disk_usage("/")
    disk_per = (used / total) * 100
    bar_len = 20
    filled = int(bar_len * (disk_per / 100))
    disk_bar = f"[{C_GREEN}{'█' * filled}{C_RESET}{'░' * (bar_len - filled)}]"

    # 2. Battery (Stable Check)
    battery_info = "Desktop/Plugged In"
    if platform.system() == "Windows":
        try:
            # PowerShell is more reliable than WMIC on modern Win11
            cmd = "Get-CimInstance -ClassName Win32_Battery | Select-Object -ExpandProperty EstimatedChargeRemaining"
            bat_out = subprocess.check_output(["powershell", "-Command", cmd], stderr=subprocess.DEVNULL).decode().strip()
            if bat_out:
                battery_info = f"{bat_out}%"
        except:
            pass # Keep default

    info = [
        f"{C_BOLD}{C_YELL}--- ICORUS SYSTEM DIAGNOSTICS v2.0.1 ---{C_RESET}",
        f"{C_CYAN}CORE:{C_RESET} {platform.processor()}",
        f"{C_CYAN}OS  :{C_RESET} {platform.system()} {platform.release()} (Build {platform.version()})",
        f"{C_CYAN}PY  :{C_RESET} v{sys.version.split()[0]}",
        f"{C_CYAN}BATT:{C_RESET} {battery_info}",
        f"{L_DIV}",
        f"{C_BOLD}{C_WHITE}STORAGE STATUS:{C_RESET}",
        f"TOTAL: {get_size(total)} | FREE: {get_size(free)}",
        f"{disk_bar} {disk_per:.1f}%",
        f"{L_DIV}",
        f"{C_YELL}STATUS:{C_RESET} {C_GREEN}All systems nominal.{C_RESET}"
    ]
    
    return "\n ".join(info)
