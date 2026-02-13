import sys, json, time, hashlib, threading, traceback, importlib.util, os, shlex, subprocess
from pathlib import Path
import getpass
import time
import os

# Enable Windows ANSI Support
if os.name == 'nt': os.system('color')

# --- GLOBAL UI CONSTANTS ---
C_BOLD, C_GREEN, C_CYAN, C_BLUE, C_RED, C_YELL, C_WHITE, C_RESET = (
    "\033[1m", "\033[92m", "\033[96m", "\033[94m", "\033[91m", "\033[93m", "\033[97m", "\033[0m"
)
DIV = f"{C_CYAN}{'━' * 90}{C_RESET}"

class IcorusCore:
    def __init__(self):
        self.root = Path(__file__).resolve().parent
        self.folders = {f: self.root / f for f in ["tools", "memories", "logs", "cache", "config"]}
        self.tools = {}      
        self.registry = {}   
        self._lock = threading.RLock()
        self._stop_event = threading.Event()
        self._error_cache = set()
        
        # --- UI CONSTANTS AS ATTRIBUTES ---
        self.C_BOLD, self.C_GREEN, self.C_CYAN, self.C_BLUE, self.C_RED, self.C_YELL, self.C_WHITE, self.C_RESET = (
            "\033[1m", "\033[92m", "\033[96m", "\033[94m", "\033[91m", "\033[93m", "\033[97m", "\033[0m"
        )

    def _ui_bar(self, label: str, t: float):
        bar_len = 40
        filled = int(bar_len * t)
        bar = f"{self.C_GREEN}{'█' * filled}{self.C_RESET}{'░' * (bar_len - filled)}"
        sys.stdout.write(f"\r\033[K {self.C_BOLD}{self.C_WHITE}INIT{self.C_RESET} [{bar}] {self.C_GREEN}{int(t*100)}%{self.C_RESET} | {label}")
        sys.stdout.flush()
        if t >= 1.0: sys.stdout.write("\n")

    def resolve_dependencies(self):
        """Modernized dependency resolver for Python 3.14 stability."""
        req_file = self.root / "requirements.txt"
        if not req_file.exists():
            with open(req_file, "w") as f: f.write("psutil\nsetuptools\n") 
        
        try:
            import importlib.metadata
            installed = {dist.metadata['Name'].lower() for dist in importlib.metadata.distributions()}
            
            with open(req_file, "r") as f:
                required = {line.strip().lower() for line in f if line.strip() and not line.startswith("#")}
            
            missing = required - installed

            if missing:
                print(f"\n{self.C_YELL}[BOOTSTRAP]{self.C_RESET} Missing dependencies: {', '.join(missing)}")
                for lib in missing:
                    self._ui_bar(f"Installing {lib}...", 0.5)
                    subprocess.check_call([sys.executable, "-m", "pip", "install", lib], 
                                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                print(f"{self.C_GREEN}[BOOTSTRAP]{self.C_RESET} Environment synchronized.")
        except Exception as e:
            print(f"\n{self.C_RED}[BOOTSTRAP] Dependency Resolver Failed:{self.C_RESET} {e}")

    def bootstrap(self):
        os.system('cls' if os.name == 'nt' else 'clear')
        print(f"{self.C_BOLD}{self.C_CYAN}")
        print("IIIIIIIIII      CCCCCCCCCCCC      OOOOOOOOO      RRRRRRRRRRRRRRRRR   UUUUUUUU     UUUUUUUU   SSSSSSSSSSSSSSS")
        print("I::::::::I   CCC::::::::::::C   OO:::::::::OO   R::::::::::::::::R  U::::::U     U::::::U SS:::::::::::::::S")
        print("I::::::::I CC:::::::::::::::C OO:::::::::::::OO R::::::RRRRRR:::::R U::::::U     U::::::US:::::SSSSSS::::::S")
        print("II::::::IIC:::::CCCCCCCC::::CO:::::::OOO:::::::ORR:::::R      R:::::RUU:::::U     U:::::UUS:::::S      SSSSSSS")
        print("  I::::I C:::::C        CCCCCCO::::::O   O::::::O  R::::R      R:::::R U::::::U     U::::::U S:::::S             ")
        print("  I::::IC:::::C               O:::::O   O:::::O  R::::R      R:::::R U::::::D     D::::::U S:::::S             ")
        print("  I::::IC:::::C               O:::::O   O:::::O  R::::RRRRRR:::::R  U::::::D     D::::::U  S::::SSSS          ")
        print("  I::::IC:::::C               O:::::O   O:::::O  R:::::::::::::RR   U::::::D     D::::::U   SS::::::SSSSS     ")
        print("  I::::IC:::::C               O:::::O   O:::::O  R::::RRRRRR:::::R  U::::::D     D::::::U     SSS::::::::SS   ")
        print("  I::::IC:::::C               O:::::O   O:::::O  R::::R      R:::::R U::::::D     D::::::U        SSSSSS::::S  ")
        print("  I::::IC:::::C               O:::::O   O:::::O  R::::R      R:::::R U::::::D     D::::::U               S:::::S")
        print("  I::::I C:::::C        CCCCCCO::::::O   O::::::O  R::::R      R:::::R U::::::U    U::::::U               S:::::S")
        print("II::::::IIC:::::CCCCCCCC::::CO:::::::OOO:::::::ORR:::::R      R:::::R U:::::::UUU:::::::U SSSSSSS      S:::::S")
        print("I::::::::I CC:::::::::::::::C OO:::::::::::::OO R::::::R      R:::::R  UU:::::::::::::UU  S::::::SSSSSS:::::S")
        print("I::::::::I   CCC::::::::::::C   OO:::::::::OO   R::::::R      R:::::R    UU:::::::::UU    S:::::::::::::::SS ")
        print("IIIIIIIIII      CCCCCCCCCCCCCCC   OOOOOOOOO      RRRRRRRR      RRRRRRR      UUUUUUUUU        SSSSSSSSSSSSSSS  ")
        print(f"{self.C_RESET}")
        
        for p in self.folders.values(): p.mkdir(parents=True, exist_ok=True)
        self.resolve_dependencies()
        
        threading.Thread(target=self._watchdog, daemon=True).start()
        self._ui_bar("System Ready", 1.0)
        print(f"{DIV}\n{self.C_BOLD} STATUS:{self.C_RESET} {self.C_GREEN}Active Monitoring Engaged (Self-Healing Mode).{self.C_RESET}\n")

    def _watchdog(self):
        while not self._stop_event.is_set():
            self.sync_tools(silent=True)
            time.sleep(5)

    def sync_tools(self, silent=False):
        found_files = list(self.folders["tools"].glob("*.py"))
        with self._lock:
            for path in found_files:
                if path.name.startswith(("_", "icorus_")): continue
                file_hash = hashlib.sha256(path.read_bytes()).hexdigest()
                
                if path.name not in self.registry or self.registry[path.name]['hash'] != file_hash:
                    try:
                        t_name = self._load_module(path, file_hash)
                        if t_name:
                            if not silent: print(f"\n{self.C_GREEN}[WATCHDOG]{self.C_RESET} Registered: '{t_name}'")
                            self._error_cache.discard(path.name)
                    except Exception as e:
                        if path.name not in self._error_cache:
                            print(f"\n{self.C_RED}[WATCHDOG]{self.C_RESET} Fail: {path.name} -> {e}")
                            self._error_cache.add(path.name)
            
            # Remove deleted tools
            current_files = [p.name for p in found_files]
            for reg_file in list(self.registry.keys()):
                if reg_file not in current_files:
                    t_name = self.registry[reg_file]['tool_name']
                    if t_name in self.tools: del self.tools[t_name]
                    del self.registry[reg_file]

    def _load_module(self, path: Path, file_hash: str):
        name = f"mod_{path.stem}_{int(time.time())}"
        spec = importlib.util.spec_from_file_location(name, str(path))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        
        meta = getattr(mod, "TOOL_META", None)
        if meta and "name" in meta:
            t_name = meta["name"]
            func = getattr(mod, meta.get("entrypoint", "run"), None)
            if callable(func):
                self.tools[t_name] = func
                self.registry[path.name] = {"tool_name": t_name, "hash": file_hash}
                return t_name
        return None

    def execute(self, name: str, arg_str: str):
        with self._lock:
            # Case-Insensitive Tool Search
            tools_map = {k.lower(): (k, v) for k, v in self.tools.items()}
            target = tools_map.get(name.lower())
            
            if not target:
                print(f"{self.C_RED}✖ Error:{self.C_RESET} Tool '{name}' not found."); return
            
            actual_name, tool_func = target

        try:
            tokens = shlex.split(arg_str)
            kwargs = {t.split("=", 1)[0]: t.split("=", 1)[1] for t in tokens if "=" in t}
        except: kwargs = {}
        
        print(f"{self.C_YELL}⚡ Launching {actual_name}...{self.C_RESET}")
        print(f"{self.C_CYAN}╒{'═'*88}╕{self.C_RESET}")
        try:
            out = tool_func(self, **kwargs)
            if out: print(f"{self.C_BOLD} OUTPUT:{self.C_RESET}\n {out}")
        except Exception as e:
            print(f"{self.C_RED} CRASH:{self.C_RESET} {e}")
            traceback.print_exc()
        print(f"{self.C_CYAN}╘{'═'*88}╛{self.C_RESET}")

    def repl(self):
        while True:
            try:
                prompt = f"{self.C_BOLD}{self.C_CYAN}icorus{self.C_RESET}{self.C_GREEN} ❯{self.C_RESET} "
                raw = input(prompt).strip()
                if not raw: continue
                if raw in ("exit", "quit"): self._stop_event.set(); break
                
                if raw == "help":
                    print(f"\n{self.C_BOLD}COMMAND DIRECTORY:{self.C_RESET}")
                    print(f" {self.C_CYAN}•{self.C_RESET} {self.C_YELL}list{self.C_RESET}       : View active tools")
                    print(f" {self.C_CYAN}•{self.C_RESET} {self.C_YELL}run <name>{self.C_RESET} : Execute a tool")
                    print(f" {self.C_CYAN}•{self.C_RESET} {self.C_YELL}cls{self.C_RESET}        : Clear screen")
                    print(f" {self.C_CYAN}•{self.C_RESET} {self.C_YELL}exit{self.C_RESET}       : Shutdown\n")
                    continue

                if raw == "list":
                    with self._lock:
                        print(f"\n{self.C_BOLD}ACTIVE DIRECTORY:{self.C_RESET}")
                        if not self.tools: print(f" {self.C_RED}(No tools registered){self.C_RESET}")
                        for t in sorted(self.tools.keys()): print(f" {self.C_CYAN}•{self.C_RESET} {t}")
                        print()
                elif raw in ("cls", "clear"):
                    os.system('cls' if os.name == 'nt' else 'clear')
                elif raw.startswith("run "):
                    parts = raw.split(" ", 2)
                    self.execute(parts[1], parts[2] if len(parts)>2 else "")
                
                # --- FRIDAY ENTITY HANDOFF ---
                elif any(k.lower() == "friday" for k in self.tools.keys()):
                    # If not a command, treat it as a conversation with Friday
                    self.execute("Friday", f"msg='{raw}'")
                
                else:
                    print(f"{self.C_RED}Unknown command. Type 'help'.{self.C_RESET}")
            except KeyboardInterrupt: self._stop_event.set(); break
        print(f"\n{self.C_YELL}System offline.{self.C_RESET}")

if __name__ == "__main__":
    brain = IcorusCore()
    brain.bootstrap()
    brain.repl()
