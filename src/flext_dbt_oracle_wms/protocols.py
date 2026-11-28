# AUTO-GENERATED FILE — Regenerate with: make check
"""Protocols for DBT Oracle WMS integration points.

Composes the family-part protocols from ``_protocols/`` (base,
``contracts``) into the public ``DbtOracleWms`` namespace rather than
re-declaring them inline, eliminating duplication of the contract defined
in ``_protocols/base.py``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_meltano import FlextMeltanoProtocols
from flext_oracle_wms import FlextOracleWmsProtocols

from flext_dbt_oracle_wms._protocols import (
    FlextDbtOracleWmsProtocolsBase,
    FlextDbtOracleWmsProtocolsConnection,
    FlextDbtOracleWmsProtocolsContracts,
    FlextDbtOracleWmsProtocolsDbt,
    FlextDbtOracleWmsProtocolsItems,
    FlextDbtOracleWmsProtocolsWorkflow,
)


class FlextDbtOracleWmsProtocols(FlextMeltanoProtocols, FlextOracleWmsProtocols):
    """Namespace for DBT Oracle WMS protocol contracts.

    Extends :class:`FlextDbtOracleWmsProtocolsBase` (source of truth for
    ``Client`` and ``Service``), composes the Oracle WMS parent contracts, and
    exposes the boundary protocols ``WmsClient`` and ``DbtRunner`` from their
    dedicated family-part modules.
    """

    class DbtOracleWms(
        FlextDbtOracleWmsProtocolsBase.DbtOracleWms,
        FlextDbtOracleWmsProtocolsBase,
        FlextDbtOracleWmsProtocolsConnection,
        FlextDbtOracleWmsProtocolsContracts,
        FlextDbtOracleWmsProtocolsDbt,
        FlextDbtOracleWmsProtocolsItems,
        FlextDbtOracleWmsProtocolsWorkflow,
    ):
        """DBT Oracle WMS protocol namespace."""


p = FlextDbtOracleWmsProtocols
__all__: list[str] = ["FlextDbtOracleWmsProtocols", "p"]
