"""
Tool template for ICORUS (tools-only core)

Rename this file (remove leading underscore) to make it load.
Example: hello_tool.py
"""

TOOL_META = {
    "name": "hello",
    "version": "1.0.0",
    "description": "A simple hello tool",
    "entrypoint": "run"
}

def run(ctx, who="world"):
    return f"Hello, {who}! (root={ctx.root_dir})"
