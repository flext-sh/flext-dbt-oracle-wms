"""Behavior contract for the FlextDbtOracleWms API facade — public API only.

Copyright (c) 2026 FLEXT Team. All rights reserved.
tests/unit/test_api
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Sequence

import flext_infra

from flext_dbt_oracle_wms.services import FlextDbtOracleWmsClient
from tests import FlextDbtOracleWms, FlextDbtOracleWmsSettings, m, p, r, tm, u


class TestsFlextDbtOracleWmsApi:
    """Behavior contract for FlextDbtOracleWms public methods."""

    _BASE_URL = "https://wms.example.com"
    _TRACKING_ID = "oracle_wms_to_dbt:dbt_oracle_wms"

    def _settings(self) -> FlextDbtOracleWmsSettings:
        return FlextDbtOracleWmsSettings.model_validate({
            "DbtOracleWms": {"oracle_wms_base_url": self._BASE_URL},
        })

    def _facade(
        self,
        *,
        wms: u.Tests.ScriptedWmsClient | None = None,
        runner: u.Tests.ScriptedDbtRunner | None = None,
    ) -> FlextDbtOracleWms:
        settings = self._settings()
        client = FlextDbtOracleWmsClient(
            settings,
            wms_client=(wms if wms is not None else u.Tests.ScriptedWmsClient()),
            meltano_runner=(
                runner if runner is not None else u.Tests.ScriptedDbtRunner()
            ),
        )
        return FlextDbtOracleWms(settings=settings, client=client)

    @staticmethod
    def test_execute_serializes_injected_settings_without_domain_io() -> None:
        """Lifecycle execution uses the JSON contract, not a domain result."""
        settings = FlextDbtOracleWmsSettings.model_validate({
            "DbtOracleWms": {"dbt_target": "execute-target", "dbt_threads": 9},
        })
        facade = FlextDbtOracleWms(settings=settings)

        result = facade.execute()

        tm.ok(result.success)
        tm.that(result.value, eq=settings.model_dump(mode="json"))
        tm.ok(facade.settings is settings)

    @staticmethod
    def test_generation_retains_its_domain_result_without_discovery() -> None:
        """Explicit entity selection generates models through real local owners."""
        settings = FlextDbtOracleWmsSettings.model_validate({})
        facade = FlextDbtOracleWms(settings=settings)

        result = facade.generate_dbt_models_from_wms(inventory_items=["item-1"])

        tm.ok(result.success)
        tm.that(result.value, is_=m.DbtOracleWms.DbtModelGenerationResult)
        tm.that(result.value.models_generated, eq=len(result.value.model_names))
        tm.ok(bool(result.value.model_names))

    @staticmethod
    def test_default_service_reads_injected_settings() -> None:
        """Test default service reads injected settings."""
        settings = FlextDbtOracleWmsSettings.model_validate({
            "DbtOracleWms": {"dbt_target": "di-probe-target", "dbt_threads": 7},
        })
        facade = FlextDbtOracleWms(settings=settings)

        tm.that(facade.service, is_=p.DbtOracleWms.Service)
        recommendation = facade.service.generate_workflow_recommendations().value
        tm.that(recommendation.target, eq=settings.DbtOracleWms.dbt_target)
        tm.that(recommendation.dbt_threads, eq=str(settings.DbtOracleWms.dbt_threads))

    def test_validate_wms_connection_succeeds_when_client_reports_healthy(self) -> None:
        """Test validate wms connection succeeds when client reports healthy."""
        facade = self._facade()

        result = facade.validate_wms_connection()

        tm.ok(result.success)
        tm.ok(result.value)

    def test_validate_wms_connection_propagates_client_connection_failure(self) -> None:
        """Test validate wms connection propagates client connection failure."""
        wms = u.Tests.ScriptedWmsClient(
            health=r[p.Api.HttpResponse].fail("Oracle WMS endpoint unreachable"),
        )
        facade = self._facade(wms=wms)

        result = facade.validate_wms_connection()

        tm.fail(result, has="unreachable")

    def test_discover_entities_returns_the_client_entity_list(self) -> None:
        """Test discover entities returns the client entity list."""
        wms = u.Tests.ScriptedWmsClient(
            entities=r[Sequence[str]].ok(["items", "shipments"]),
        )
        facade = self._facade(wms=wms)

        result = facade.discover_oracle_wms_entities()

        tm.ok(result.success)
        tm.that(result.value, eq=["items", "shipments"])

    def test_discover_entities_propagates_client_discovery_failure(self) -> None:
        """Test discover entities propagates client discovery failure."""
        wms = u.Tests.ScriptedWmsClient(
            entities=r[Sequence[str]].fail("entity catalog unavailable"),
        )
        facade = self._facade(wms=wms)

        result = facade.discover_oracle_wms_entities()

        tm.fail(result, has="catalog")

    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "entity_name", ["items", "shipments"]
    )
    def test_extract_returns_records_for_the_requested_entity(
        self,
        entity_name: str,
    ) -> None:
        """Test extract returns records for the requested entity."""
        wms = u.Tests.ScriptedWmsClient()
        facade = self._facade(wms=wms)

        result = facade.extract_oracle_wms_data(entity_name)

        tm.ok(result.success)
        tm.that(result.value, eq=[{"entity": entity_name}])
        tm.that(wms.extracted_entities, eq=(entity_name,))

    def test_entity_lookups_filter_before_validating(self) -> None:
        """Resolve each public lookup by its own alternate identifier."""
        wms = u.Tests.ScriptedWmsClient(
            records_by_entity={
                "items": ({"sku": "other"}, {"sku": "sku-2", "id": "i2"}),
                "shipments": ({"tracking_number": "track-1", "id": "s1"},),
            },
        )
        facade = self._facade(wms=wms)

        item = facade.fetch_wms_inventory_info("sku-2")
        shipment = facade.fetch_wms_shipment_info("track-1")

        tm.that(tm.ok(item), eq=m.OracleWms.InventoryItem(id="i2", sku="sku-2"))
        tm.that(
            tm.ok(shipment),
            eq=m.OracleWms.Shipment(id="s1", tracking_number="track-1"),
        )
        tm.that(wms.extracted_entities, eq=("items", "shipments"))

    def test_entity_lookups_propagate_missing_identifiers(self) -> None:
        """Unmatched identifiers retain the failure from the matching entity."""
        facade = self._facade()

        tm.fail(facade.fetch_wms_inventory_info("missing"), has="No items records")
        tm.fail(facade.fetch_wms_shipment_info("missing"), has="No shipments records")

    def test_run_workflow_with_transformations_returns_pipeline_summary(self) -> None:
        """Test run workflow with transformations returns pipeline summary."""
        facade = self._facade()

        result = facade.run_oracle_wms_to_dbt_workflow(
            inventory_items=["item-1"],
            generate_models=False,
            run_transformations=True,
        )

        tm.ok(result.success)
        tm.that(result.value.workflow_status, eq="completed")
        tm.that(result.value.entity_names, eq=("items",))
        tm.that(result.value.tracking_id, eq=self._TRACKING_ID)

    def test_run_workflow_default_path_extracts_metadata(self) -> None:
        """Test run workflow default path extracts metadata."""
        wms = u.Tests.ScriptedWmsClient(
            records_by_entity={
                "items": ({"item_id": "item-1"},),
                "shipments": ({"shipment_id": "shp-1"},),
            },
        )
        facade = self._facade(wms=wms)

        result = facade.run_oracle_wms_to_dbt_workflow(
            inventory_items=["item-1"],
            generate_models=False,
            run_transformations=False,
        )

        tm.ok(result.success)
        tm.that(result.value.workflow_status, eq="metadata_extracted")
        tm.that(result.value.tracking_id, eq=self._TRACKING_ID)

    def test_run_workflow_propagates_pipeline_failure(self) -> None:
        """Test run workflow propagates pipeline failure."""
        runner = u.Tests.ScriptedDbtRunner(
            r[p.Meltano.CommandExecutionResult].fail("pipeline transformation aborted"),
        )
        facade = self._facade(runner=runner)

        result = facade.run_oracle_wms_to_dbt_workflow(
            inventory_items=["item-1"],
            generate_models=False,
            run_transformations=True,
        )

        tm.fail(result, has="aborted")
        tm.that(runner.calls, eq=1)
