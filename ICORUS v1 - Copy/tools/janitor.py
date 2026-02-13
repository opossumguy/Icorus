import os
import shutil
from pathlib import Path

TOOL_META = {
    "name": "janitor",
    "version": "1.2.0",
    "description": "Deep cleans tools, sources, and __pycache__ ghosts",
    "entrypoint": "run"
}

def run(ctx, target=None, purge=False):
    tools_dir = ctx.folders["tools"]
    sources_dir = tools_dir / "digested_sources"
    
    # 1. Internal function to wipe pycache
    def wipe_pycache(target_dir):
        cleared = 0
        for p in Path(target_dir).rglob("__pycache__"):
            if p.is_dir():
                shutil.rmtree(p)
                cleared += 1
        return cleared

    if purge:
        print("[JANITOR] Performing Deep Purge (including bytecode)...")
        count = 0
        # Remove all stubs
        for stub in tools_dir.glob("digested_*.py"):
            try:
                stub.unlink()
                count += 1
            except: pass
        
        # Clear sources and bytecode
        if sources_dir.exists():
            shutil.rmtree(sources_dir)
            sources_dir.mkdir()
            (sources_dir / "__init__.py").touch()
        
        py_cleared = wipe_pycache(tools_dir)
        
        ctx.sync_tools()
        return f"Purge complete. Deleted {count} stubs and cleared {py_cleared} pycache folders."

    if not target:
        return "Usage: run janitor target=name OR run janitor purge=True"

    # Specific cleanup
    stub_name = f"digested_{target}.py"
    stub_path = tools_dir / stub_name
    source_path = sources_dir / f"src_{target}.py"
    
    deleted = []
    if stub_path.exists():
        stub_path.unlink()
        deleted.append(f"Stub: {stub_name}")
    
    if source_path.exists():
        source_path.unlink()
        deleted.append(f"Source: {source_path.name}")

    # Always wipe pycache on a target hit to be safe
    wipe_pycache(tools_dir)

    if not deleted:
        return f"Janitor: No digested files found for '{target}'."

    ctx.sync_tools()
    return "Cleanup successful (Bytecode cleared):\n - " + "\n - ".join(deleted)
