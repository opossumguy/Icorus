import os, re
from pathlib import Path

TOOL_META = {
    "name": "cannibal",
    "version": "2.0.0",
    "description": "Refines and ingests raw code into the ICORUS ecosystem."
}

def run(ctx, source=None, **kwargs):
    if not source: return "Error: Provide a 'source' file path to ingest."
    
    source_path = Path(source)
    if not source_path.exists(): return f"Error: {source} not found."

    raw_code = source_path.read_text()
    
    # 1. Extraction: Find all 'import' statements
    imports = re.findall(r"^(?:import|from)\s+([a-zA-Z0-9_]+)", raw_code, re.M)
    # Filter out standard libs (this is a basic list, can be expanded)
    std_libs = ['os', 'sys', 'time', 'math', 're', 'json', 'threading', 'pathlib', 'subprocess']
    deps = [lib for lib in set(imports) if lib not in std_libs]

    # 2. Refinery: Wrap the code in the ICORUS framework
    refined_code = f"""# ICORUS REFINED TOOL
REQUIRED_LIBS = {deps}

TOOL_META = {{
    "name": "{source_path.stem}",
    "version": "1.0.0-ingested",
    "entrypoint": "run"
}}

def run(ctx, **kwargs):
    # --- INGESTED CODE START ---
{re.sub('^', '    ', raw_code, flags=re.M)}
    # --- INGESTED CODE END ---
    return "Ingested script executed successfully."
"""

    # 3. Digestion: Move to tools folder
    dest = ctx.folders["tools"] / f"{source_path.stem}.py"
    dest.write_text(refined_code)
    
    return f"Refined and Ingested {source_path.name}. Watchdog will sync in 10s."
