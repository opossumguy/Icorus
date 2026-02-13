import os
import shutil
from pathlib import Path

TOOL_META = {
    "name": "systemclean",
    "version": "1.1.0",
    "description": "25B PMCS: Aggressive purge of Python cache, Icarus logs, and system temp files."
}

def get_size(path):
    """Calculate size of a file or directory in MB."""
    try:
        if path.is_file():
            return path.stat().st_size / (1024 * 1024)
        return sum(f.stat().st_size for f in path.rglob('*') if f.is_file()) / (1024 * 1024)
    except: return 0

def run(ctx, mode="standard", **kwargs):
    reclaimed = 0
    report = []
    
    # 1. Icarus Maintenance (Python Caches & Logs)
    targets = list(ctx.root.rglob("__pycache__")) + list(ctx.folders["logs"].glob("*.log"))
    
    for item in targets:
        size = get_size(item)
        try:
            if item.is_file(): item.unlink()
            else: shutil.rmtree(item)
            reclaimed += size
        except: pass
    
    report.append(f"{ctx.C_GREEN}[ICARUS]{ctx.C_RESET} Internal hygiene complete.")

    # 2. Windows Temp Purge (The heavy lifter)
    if mode == "deep":
        sys_temp = Path(os.environ.get('TEMP', ''))
        if sys_temp.exists():
            for item in sys_temp.iterdir():
                size = get_size(item)
                try:
                    if item.is_file(): item.unlink()
                    elif item.is_dir(): shutil.rmtree(item)
                    reclaimed += size
                except: continue # Skip files currently locked by Windows

        report.append(f"{ctx.C_CYAN}[SYSTEM]{ctx.C_RESET} Windows temporary files purged.")

    # Final Tactical Summary
    results = [
        f"{ctx.C_BOLD}{ctx.C_YELL}--- SYSTEMCLEAN: MAINTENANCE REPORT ---{ctx.C_RESET}",
        "\n ".join(report),
        f"{ctx.C_CYAN}{'━' * 45}{ctx.C_RESET}",
        f"TOTAL SPACE RECLAIMED: {ctx.C_GREEN}{reclaimed:.2f} MB{ctx.C_RESET}",
        f"CURRENT DISK STATUS  : {ctx.C_WHITE}Monitoring active.{ctx.C_RESET}"
    ]

    return "\n ".join(results)
