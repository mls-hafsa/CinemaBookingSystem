"""Локальный запуск из PyCharm или start.bat."""

import os
from pathlib import Path
import threading
import webbrowser
import uvicorn

if __name__ == "__main__":
    os.environ.setdefault("LUMI_DEMO", "1")
    os.chdir(Path(__file__).resolve().parent)
    if not Path("web/dist/index.html").exists():
        raise SystemExit("Сначала выполните setup.bat или npm run build в web")
    port = int(os.getenv("LUMI_PORT", "8000"))
    if os.getenv("LUMI_BROWSER", "1") == "1":
        threading.Timer(2, webbrowser.open, args=[f"http://127.0.0.1:{port}"]).start()
    uvicorn.run("backend.api:app", host="127.0.0.1", port=port)
