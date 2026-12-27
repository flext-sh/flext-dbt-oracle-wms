"""Connections that the WMS check leaves behind, measured by a loopback peer.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Generator
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from queue import Queue
from threading import Thread
from typing import override

import pytest
from flext_oracle_wms import FlextOracleWmsSettings

from tests import (
    FlextDbtOracleWms,
    FlextDbtOracleWmsClient,
    FlextDbtOracleWmsSettings,
    tm,
    u,
)


class TestsFlextDbtOracleWmsConnection:
    """The connection check closes every connection that it opens."""

    @staticmethod
    @contextmanager
    def _peer(status: int, opened: list[str], closed: Queue[str]) -> Generator[str]:
        """Answer each call with ``status`` and keep every connection open.

        ``opened`` and ``closed`` receive one item for each connection: when the
        peer accepts it, and when the client closes it.

        Yields:
            The base URL of the peer.

        """

        class Handler(BaseHTTPRequestHandler):
            """Answer the health call."""

            protocol_version = "HTTP/1.1"

            @override
            def setup(self) -> None:
                """Record the accepted connection."""
                opened.append(str(self.client_address))
                super().setup()

            @override
            def finish(self) -> None:
                """Record the connection that the client closed."""
                super().finish()
                closed.put(str(self.client_address))

            def do_GET(self) -> None:
                """Return one empty JSON object."""
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", "2")
                self.end_headers()
                self.wfile.write(b"{}")

        with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
            # The default poll makes every shutdown wait up to half a second.
            thread = Thread(target=server.serve_forever, args=(0.01,), daemon=True)
            thread.start()
            try:
                yield f"http://127.0.0.1:{server.server_port}"
            finally:
                server.shutdown()
                thread.join()

    @pytest.mark.parametrize(("status", "healthy"), [(200, True), (503, False)])
    def test_the_check_leaves_no_connection(
        self, status: int, *, healthy: bool
    ) -> None:
        """The peer sees the connection closed while the client is still alive."""
        opened: list[str] = []
        closed: Queue[str] = Queue()
        with self._peer(status, opened, closed) as base_url:
            settings = FlextDbtOracleWmsSettings.model_validate({
                "DbtOracleWms": {"oracle_wms_base_url": base_url},
            })
            wms = u.OracleWms.Client(
                settings=FlextOracleWmsSettings.model_validate({
                    "OracleWms": {
                        "base_url": base_url,
                        "username": "test_user",
                        "password": "test",
                    },
                })
            )
            facade = FlextDbtOracleWms(
                settings=settings,
                client=FlextDbtOracleWmsClient(settings, wms_client=wms),
            )
            result = facade.validate_wms_connection()

            tm.that(result.success, eq=healthy)
            tm.that(opened, empty=False)
            tm.that(sorted(closed.get(timeout=1) for _ in opened), eq=sorted(opened))
            tm.that(facade.settings is settings)
