import sys
import subprocess
import importlib.util
import time
import tkinter as tk
from tkinter import ttk

TOOL_META = {
    "name": "mechanic",
    "version": "1.0.0",
    "description": "System Bootstrap: Auto-installs missing dependencies on startup."
}

REQUIRED = ["opencv-python", "psutil", "numpy"]

def show_loading_window(missing):
    root = tk.Tk()
    root.title("ICORUS MECHANIC - DEPLOYING DEPENDENCIES")
    root.geometry("400x150")
    root.configure(bg="#000000")
    
    label = tk.Label(root, text=f"Installing: {', '.join(missing)}", fg="#00FF00", bg="#000000", font=("Courier", 10))
    label.pack(pady=20)
    
    progress = ttk.Progressbar(root, orient="horizontal", length=300, mode="determinate")
    progress.pack(pady=10)
    
    # Simple loop to simulate/track the install
    for i in range(101):
        time.sleep(0.03)
        progress['value'] = i
        root.update()
    
    root.destroy()

def run(ctx=None, **kwargs):
    missing = []
    for lib in REQUIRED:
        # Standardize lib name for import check
        check_name = lib.split('-')[0] if '-' in lib else lib
        if importlib.util.find_spec(check_name) is None:
            missing.append(lib)

    if missing:
        print(f"\033[1;33m[MECHANIC] Found {len(missing)} missing components. Launching GUI...\033[0m")
        show_loading_window(missing)
        
        for lib in missing:
            subprocess.check_call([sys.executable, "-m", "pip", "install", lib])
        
        print("""
            \033[1;32m
                                                                                                  
                                                                                    
                                                                                    
                                                                                    
                                                                                    
                                                                                    
                                               ███                                  
                                              ██████                                
                                              ██████                                
                                             ████████                               
                                             ████████                               
                                            ████████                                
                                          ██████████                                
                                        ███████████                                 
                                     █████████████                                  
                                    █████████████                                   
                                  ███████████████                                   
                                 ███████████████████████████████                    
                                █████████████████████████████████                   
                               ███████████████████████████████████                  
                  █████████  ████████████████████████████████████                   
                  █████████  ████████████████████████████████████                   
                  █████████  ████████████████████████████████████                   
                  █████████  █████████████████████████████████████                  
                  █████████  █████████████████████████████████████                  
                  █████████  ████████████████████████████████████                   
                  █████████  ███████████████████████████████████                    
                  █████████  ████████████████████████████████████                   
                  █████████  ███████████████████████████████████                    
                  █████████  ██████████████████████████████████                     
                  █████████  █████████████████████████████████                      
                  █████████  █████████████████████████████████                      
                  █████████  ████████████████████████████████                       
                                        █████████████████                           
                                                                                    
                                                                                    
                                                                                    
                                                                                    
                                                                                    
                                                                                    
             SYSTEM READY
            \033[0m
        """)
        return "Bootstrap complete."
    
    return "All dependencies satisfied."
