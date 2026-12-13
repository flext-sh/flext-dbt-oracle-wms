# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Dbt Oracle Wms. Utilities package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_dbt_oracle_wms._utilities.base import FlextDbtOracleWmsUtilitiesBase
    from flext_dbt_oracle_wms._utilities.model_builder import (
        FlextDbtOracleWmsUtilitiesModelBuilder,
    )
    from flext_dbt_oracle_wms._utilities.service import (
        FlextDbtOracleWmsUtilitiesService,
    )
    from flext_dbt_oracle_wms._utilities.transformer import (
        FlextDbtOracleWmsUtilitiesTransformer,
    )


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextDbtOracleWmsUtilitiesBase": ".base",
    "FlextDbtOracleWmsUtilitiesModelBuilder": ".model_builder",
    "FlextDbtOracleWmsUtilitiesService": ".service",
    "FlextDbtOracleWmsUtilitiesTransformer": ".transformer",
}
__all__ = (
    "FlextDbtOracleWmsUtilitiesBase",
    "FlextDbtOracleWmsUtilitiesModelBuilder",
    "FlextDbtOracleWmsUtilitiesService",
    "FlextDbtOracleWmsUtilitiesTransformer",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
