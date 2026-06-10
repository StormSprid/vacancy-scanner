import asyncio
import json
import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

_start_time: datetime = datetime.now(timezone.utc)


async def _handle(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
    try:
        raw = await asyncio.wait_for(reader.read(1024), timeout=5)
        first_line = raw.decode(errors="ignore").split("\r\n")[0]
        path = first_line.split(" ")[1] if len(first_line.split(" ")) > 1 else "/"

        if path == "/isAlive":
            uptime = datetime.now(timezone.utc) - _start_time
            total_seconds = int(uptime.total_seconds())
            body = json.dumps({
                "status": "ok",
                "uptime_seconds": total_seconds,
                "uptime": f"{total_seconds // 3600}h {(total_seconds % 3600) // 60}m {total_seconds % 60}s",
                "started_at": _start_time.isoformat(),
            })
            status = "200 OK"
        else:
            body = json.dumps({"error": "not found"})
            status = "404 Not Found"

        encoded = body.encode()
        response = (
            f"HTTP/1.1 {status}\r\n"
            f"Content-Type: application/json\r\n"
            f"Content-Length: {len(encoded)}\r\n"
            f"Connection: close\r\n"
            f"\r\n"
        ).encode() + encoded

        writer.write(response)
        await writer.drain()
    except Exception:
        pass
    finally:
        writer.close()


async def start_health_server(port: int) -> asyncio.Server:
    server = await asyncio.start_server(_handle, "0.0.0.0", port)
    logger.info("Health check listening on http://0.0.0.0:%d/isAlive", port)
    return server
