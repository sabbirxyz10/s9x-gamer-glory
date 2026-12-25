# -*- coding: utf-8 -*-
import faulthandler
import os
import sys
import traceback

faulthandler.enable()
os.environ["PYTHONUNBUFFERED"] = "1"

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

print("[S9X BOOT] Starting diagnostic runner...", flush=True)
print(f"[S9X BOOT] Python: {sys.version}", flush=True)

try:
    import asyncio
    import app

    print("[S9X BOOT] app imported successfully. Running main()...", flush=True)
    asyncio.run(app.main())

except SystemExit as e:
    print(f"\n[S9X CRASH] sys.exit() called! code={e.code}", flush=True)
    traceback.print_exc()
    sys.stdout.flush()
    sys.stderr.flush()

except BaseException as e:
    print(f"\n[S9X CRASH] {type(e).__name__}: {e}", flush=True)
    traceback.print_exc()
    sys.stdout.flush()
    sys.stderr.flush()
