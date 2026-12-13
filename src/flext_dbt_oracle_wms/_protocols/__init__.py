# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Dbt Oracle Wms. Protocols package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_dbt_oracle_wms._protocols.base import FlextDbtOracleWmsProtocolsBase
    from flext_dbt_oracle_wms._protocols.connection import (
        FlextDbtOracleWmsProtocolsConnection,
    )
    from flext_dbt_oracle_wms._protocols.contracts import (
        FlextDbtOracleWmsProtocolsContracts,
    )
    from flext_dbt_oracle_wms._protocols.dbt import FlextDbtOracleWmsProtocolsDbt
    from flext_dbt_oracle_wms._protocols.dbt_runner import (
        FlextDbtOracleWmsProtocolsDbtRunner,
    )
    from flext_dbt_oracle_wms._protocols.items import FlextDbtOracleWmsProtocolsItems
    from flext_dbt_oracle_wms._protocols.wms_client import (
        FlextDbtOracleWmsProtocolsWmsClient,
    )
    from flext_dbt_oracle_wms._protocols.workflow import (
        FlextDbtOracleWmsProtocolsWorkflow,
    )


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextDbtOracleWmsProtocolsBase": ".base",
    "FlextDbtOracleWmsProtocolsConnection": ".connection",
    "FlextDbtOracleWmsProtocolsContracts": ".contracts",
    "FlextDbtOracleWmsProtocolsDbt": ".dbt",
    "FlextDbtOracleWmsProtocolsDbtRunner": ".dbt_runner",
    "FlextDbtOracleWmsProtocolsItems": ".items",
    "FlextDbtOracleWmsProtocolsWmsClient": ".wms_client",
    "FlextDbtOracleWmsProtocolsWorkflow": ".workflow",
}
__all__ = (
    "FlextDbtOracleWmsProtocolsBase",
    "FlextDbtOracleWmsProtocolsConnection",
    "FlextDbtOracleWmsProtocolsContracts",
    "FlextDbtOracleWmsProtocolsDbt",
    "FlextDbtOracleWmsProtocolsDbtRunner",
    "FlextDbtOracleWmsProtocolsItems",
    "FlextDbtOracleWmsProtocolsWmsClient",
    "FlextDbtOracleWmsProtocolsWorkflow",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
