import sys, subprocess, time, os, traceback

# Force Import Check
try:
    import tkinter as tk
    from tkinter import ttk
    import importlib.metadata
except ImportError as e:
    print(f"CRITICAL: Missing Core Component -> {e}")
    sys.exit(1)

REQUIRED_LIBS = ["psutil", "opencv-python", "numpy"]
TARGET_MAIN = "ICORUS_BRAIN.py"

def show_gui(missing):
    try:
        root = tk.Tk()
        root.title("ICORUS MECHANIC")
        root.geometry("400x150")
        root.configure(bg="black")
        
        # UI Setup
        tk.Label(root, text="REPAIRING ENVIRONMENT...", fg="green", bg="black").pack(pady=10)
        progress = ttk.Progressbar(root, length=300, mode='determinate')
        progress.pack(pady=10)
        
        step = 100 / len(missing)
        for lib in missing:
            # The actual install strike
            subprocess.check_call([sys.executable, "-m", "pip", "install", lib])
            progress['value'] += step
            root.update()
            
        time.sleep(1)
        root.destroy()
    except Exception:
        print("GUI Failed to initialize. Falling back to terminal install...")
        for lib in missing:
            subprocess.check_call([sys.executable, "-m", "pip", "install", lib])

def run_mechanic():
    try:
        os.system('cls' if os.name == 'nt' else 'clear')
        print("MECHANIC: Checking Dependencies...")
        
        # Check installed packages
        dists = importlib.metadata.distributions()
        installed = {d.metadata['Name'].lower() for d in dists}
        missing = [lib for lib in REQUIRED_LIBS if lib.lower() not in installed]

        if missing:
            show_gui(missing)
            print("\033[92m[REPAIRED] Thumbs up! Environment Clear.\033[0m")
        else:
            print("\033[94m[STABLE] No repairs needed.\033[0m")

        # Handoff
        if os.path.exists(TARGET_MAIN):
            print(f"Launching {TARGET_MAIN}...")
            # Use subprocess.run to keep the window open if the Brain crashes
            subprocess.run([sys.executable, TARGET_MAIN])
        else:
            print(f"ERROR: Cannot find {TARGET_MAIN} in {os.getcwd()}")
            input("Press Enter to exit...")

    except Exception:
        traceback.print_exc()
        input("Mechanic crashed. Review error above and press Enter...")

if __name__ == "__main__":
    run_mechanic()
