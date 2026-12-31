"""Constants for api.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import ClassVar


class TestsFlextDbtOracleWmsConstantsApi:
    """Constants for api."""

    BASE_URL: ClassVar[str] = "https://wms.example.com"

    TRACKING_ID: ClassVar[str] = "oracle_wms_to_dbt:dbt_oracle_wms"


__all__: list[str] = ["TestsFlextDbtOracleWmsConstantsApi"]
