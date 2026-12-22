"""Sandbox entrypoint: copy PREDICTED.json to /output (stdlib only, offline)."""
import os, shutil, sys
from pathlib import Path
def main():
    bot=Path(os.environ.get("MAKEFUN_BOT_DIR","/bot")); out=Path(os.environ.get("MAKEFUN_OUTPUT_DIR","/output"))
    out.mkdir(parents=True,exist_ok=True)
    try: shutil.copyfile(bot/"PREDICTED.json", out/"PREDICTED.json")
    except OSError as e: print(f"copy failed: {e}",file=sys.stderr); return 1
    return 0
if __name__=="__main__": raise SystemExit(main())
