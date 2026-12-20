"""Public API facade for DBT Oracle WMS operations.

MRO facade composing the service mixins from ``services/`` (canonical FLEXT
structure per AGENTS.md §U15).

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_dbt_oracle_wms.services import FlextDbtOracleWmsWorkflow

if TYPE_CHECKING:
    from flext_dbt_oracle_wms import FlextDbtOracleWmsSettings, p


class FlextDbtOracleWms(FlextDbtOracleWmsWorkflow):
    """Unified DBT Oracle WMS facade for extraction, modeling, and workflows."""

    def __init__(
        self,
        settings: FlextDbtOracleWmsSettings | None = None,
        client: p.DbtOracleWms.Client | None = None,
        service: p.DbtOracleWms.Service | None = None,
    ) -> None:
        """Initialize the public DBT Oracle WMS facade.

        Args:
            settings: Settings contract; the global settings singleton is
                used when omitted.
            client: Injected WMS client boundary; a real client is created
                lazily when omitted.
            service: Injected workflow service boundary; a default service
                is created lazily when omitted.

        """
        super().__init__(settings=settings, client=client, service=service)


dbt_oracle_wms: FlextDbtOracleWms
"""The process-wide dbt_oracle_wms facade singleton; resolved on first read."""


def __getattr__(name: str) -> FlextDbtOracleWms:
    """Resolve the dbt_oracle_wms singleton only when it is read.

    Returns:
        The validated process-wide singleton.

    Raises:
        AttributeError: For any other name.

    """
    if name == "dbt_oracle_wms":
        return FlextDbtOracleWms.fetch_global()
    raise AttributeError(name)


__all__: list[str] = ["FlextDbtOracleWms", "dbt_oracle_wms"]
