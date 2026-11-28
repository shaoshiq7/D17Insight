"""Persistent MCP connection owned by one coroutine for its entire lifetime."""

from __future__ import annotations

import asyncio
import concurrent.futures
import json
import os
import sys
import threading
from pathlib import Path


class BusinessMCPManager:
    """Bridge synchronous LangGraph nodes to a persistent stdio MCP service."""

    def __init__(self, root: str | Path, run_id: str, allow_python: bool = False):
        self.root, self.run_id, self.allow_python = (
            Path(root).resolve(),
            run_id,
            allow_python,
        )
        self.ready = concurrent.futures.Future()
        self.uncertain = False
        self.thread = threading.Thread(target=self._thread_main, daemon=True)
        self.thread.start()
        self.ready.result(timeout=60)

    def _thread_main(self):
        try:
            asyncio.run(self._serve())
        except BaseException as exc:
            if not self.ready.done():
                self.ready.set_exception(exc)
            self.failure = exc

    async def _serve(self):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client

        self.loop = asyncio.get_running_loop()
        self.queue = asyncio.Queue()
        args = [
            "-m",
            "src.mcp_servers.data_analysis",
            "--root",
            str(self.root),
            "--run-id",
            self.run_id,
        ]
        if self.allow_python:
            args.append("--allow-python")
        env = {
            k: v
            for k, v in os.environ.items()
            if k
            in {"SYSTEMROOT", "WINDIR", "TEMP", "TMP", "PATH", "NO_PROXY", "no_proxy"}
        }
        # Only backend-required credentials cross into the MCP business process.
        # Chat model credentials and arbitrary parent environment variables do not.
        for key in (
            "DATAGEN_DATABASE_URL",
            "DATAGEN_QUERY_DATABASE_URL",
            "DATAGEN_METADATA_SCHEMA",
            "DATAGEN_EMBEDDING_URL",
            "DATAGEN_EMBEDDING_API_KEY",
            "DATAGEN_EMBEDDING_MODEL",
            "DATAGEN_EMBEDDING_DIMENSIONS",
            "DATAGEN_RERANK_URL",
            "DATAGEN_RERANK_API_KEY",
            "DATAGEN_RERANK_MODEL",
        ):
            if key in os.environ:
                env[key] = os.environ[key]
        for name in ("tmp", "matplotlib"):
            (self.root / name).mkdir(exist_ok=True)
        env.update(
            {
                "TEMP": str(self.root / "tmp"),
                "TMP": str(self.root / "tmp"),
                "MPLCONFIGDIR": str(self.root / "matplotlib"),
                "MPLBACKEND": "Agg",
            }
        )
        params = StdioServerParameters(
            command=sys.executable,
            args=args,
            env=env,
            cwd=str(Path(__file__).resolve().parents[2]),
        )
        with (self.root / "mcp.log").open("a", encoding="utf-8") as log:
            async with stdio_client(params, errlog=log) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    self.ready.set_result(True)
                    while True:
                        item = await self.queue.get()
                        if item is None:
                            break
                        operation, name, arguments, future = item
                        try:
                            if operation == "discover":
                                tools, cursor = [], None
                                while True:
                                    page = await session.list_tools(cursor=cursor)
                                    tools.extend(
                                        t.model_dump(by_alias=True) for t in page.tools
                                    )
                                    packet = page.model_dump(by_alias=True)
                                    cursor = packet.get("nextCursor")
                                    if not cursor:
                                        break
                                value = tools
                            else:
                                response = await session.call_tool(
                                    name, arguments=arguments
                                )
                                packet = response.model_dump(by_alias=True)
                                if packet.get("isError"):
                                    value = {
                                        "status": "error",
                                        "error_type": "mcp_tool_error",
                                        "details": packet.get("content"),
                                    }
                                else:
                                    value = packet.get("structuredContent")
                                    if value is None:
                                        raw = "\n".join(
                                            c.get("text", "")
                                            for c in packet.get("content", [])
                                            if c.get("type") == "text"
                                        )
                                        value = json.loads(raw)
                                    if (
                                        isinstance(value, dict)
                                        and set(value) == {"result"}
                                        and isinstance(value["result"], dict)
                                    ):
                                        value = value["result"]
                            if not future.done():
                                future.set_result(value)
                        except Exception as exc:
                            if not future.done():
                                future.set_exception(exc)

    def _request(self, operation, name=None, arguments=None):
        if self.uncertain:
            raise RuntimeError(
                "Previous MCP operation outcome is uncertain; stop this run and inspect receipts"
            )
        if not self.thread.is_alive():
            raise RuntimeError("MCP owner thread stopped")
        future = concurrent.futures.Future()
        self.loop.call_soon_threadsafe(
            self.queue.put_nowait, (operation, name, arguments, future)
        )
        try:
            return future.result(timeout=90)
        except concurrent.futures.TimeoutError:
            self.uncertain = True
            raise

    def discover_tools(self) -> list[dict]:
        return self._request("discover")

    def call_tool(self, server_name: str, tool_name: str, arguments: dict) -> dict:
        if server_name != "data-analysis":
            raise PermissionError("Unknown MCP server")
        # Do not automatically replay operations whose execution status is uncertain.
        return self._request("call", tool_name, arguments)

    def close(self):
        if self.thread.is_alive():
            self.loop.call_soon_threadsafe(self.queue.put_nowait, None)
            self.thread.join(timeout=20)
            if self.thread.is_alive():
                raise TimeoutError("MCP service did not close cleanly")
