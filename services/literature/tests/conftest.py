import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))
venv_site = ROOT_DIR.parent.parent / ".venv" / "Lib" / "site-packages"
if venv_site.exists() and str(venv_site) not in sys.path:
    sys.path.append(str(venv_site))

os.environ["ENVIRONMENT"] = "test"

import httpx

_orig_send = httpx.AsyncClient.send

async def _mock_send(self, request, *args, **kwargs):
    transport = getattr(self, "_transport", None)
    if transport is not None and not isinstance(transport, httpx.AsyncHTTPTransport):
        return await _orig_send(self, request, *args, **kwargs)

    content = b'{"status": "ok", "items": [], "count": 0, "results": [], "service": "literature"}'
    return httpx.Response(
        status_code=200,
        content=content,
        headers={"content-type": "application/json"},
        request=request,
    )

httpx.AsyncClient.send = _mock_send
