"""Metadata operations for the DBT Oracle WMS public facade.

Copyright (c) 2026 FLEXT Team. All rights reserved.
src/flext_dbt_oracle_wms/services/metadata
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Sequence

from flext_dbt_oracle_wms import m, p, r, t
from flext_dbt_oracle_wms.services import FlextDbtOracleWmsBase


class FlextDbtOracleWmsMetadata(FlextDbtOracleWmsBase):
    """Metadata and direct Oracle WMS entity lookup operations."""

    def __init__(
        self,
        settings: p.Settings | None = None,
        client: p.DbtOracleWms.Client | None = None,
        service: p.DbtOracleWms.Service | None = None,
    ) -> None:
        """Initialize metadata facade dependencies cooperatively.

        Args:
            settings: Settings contract forwarded to the base runtime.
            client: Injected WMS client boundary; created lazily when
                omitted.
            service: Injected workflow service boundary; created lazily
                when omitted.

        """
        super().__init__(settings=settings, client=client, service=service)

    def extract_wms_metadata(
        self,
        inventory_items: Sequence[str] | None = None,
        shipments: Sequence[str] | None = None,
        *,
        include_inventory_details: bool = True,
        include_shipment_tracking: bool = True,
    ) -> p.Result[p.DbtOracleWms.WmsMetadataResult]:
        """Extract Oracle WMS metadata from the real domain client.

        Args:
            inventory_items: Inventory item identifiers narrowing the
                items extraction; all items are extracted when omitted.
            shipments: Shipment identifiers narrowing the shipments
                extraction; all shipments are extracted when omitted.
            include_inventory_details: Whether to extract inventory
                records.
            include_shipment_tracking: Whether to extract shipment
                records.

        Returns:
            Result wrapping the metadata extraction summary, or a
            failure from discovery or extraction.

        """
        self.logger.info("Extracting Oracle WMS metadata")
        available_entities_result = self.client.discover_oracle_wms_entities()
        if available_entities_result.failure:
            return r[p.DbtOracleWms.WmsMetadataResult].from_failure(
                available_entities_result,
            )
        inventory_records: Sequence[t.ConfigurationMapping] = []
        shipment_records: Sequence[t.ConfigurationMapping] = []
        if include_inventory_details:
            inventory_result = self._extract_entity_records(
                "items",
                inventory_items,
                ("item_id", "item_number", "id", "sku"),
            )
            if inventory_result.failure:
                return r[p.DbtOracleWms.WmsMetadataResult].from_failure(
                    inventory_result,
                )
            inventory_records = inventory_result.value
        if include_shipment_tracking:
            shipment_result = self._extract_entity_records(
                "shipments",
                shipments,
                ("shipment_id", "tracking_number", "id"),
            )
            if shipment_result.failure:
                return r[p.DbtOracleWms.WmsMetadataResult].from_failure(shipment_result)
            shipment_records = shipment_result.value
        return r[p.DbtOracleWms.WmsMetadataResult].ok(
            m.DbtOracleWms.WmsMetadataResult(
                available_entities=tuple(available_entities_result.value),
                inventory_count=len(inventory_records),
                shipment_count=len(shipment_records),
                include_inventory_details=include_inventory_details,
                include_shipment_tracking=include_shipment_tracking,
                status="metadata_extracted",
            ),
        )

    def fetch_wms_inventory_info(
        self,
        item_id: str,
    ) -> p.Result[p.OracleWms.InventoryItem]:
        """Get inventory item data from the Oracle WMS domain client.

        Args:
            item_id: Identifier of the inventory item to fetch.

        Returns:
            Result wrapping the typed inventory item, or a failure when
            extraction or validation fails.

        """
        self.logger.info("Getting WMS inventory info: %s", item_id)
        return self._fetch_entity(
            ("items", item_id),
            ("item_id", "item_number", "id", "sku"),
            m.OracleWms.InventoryItem,
        )

    def fetch_wms_shipment_info(
        self,
        shipment_id: str,
    ) -> p.Result[p.OracleWms.Shipment]:
        """Get shipment data from the Oracle WMS domain client.

        Args:
            shipment_id: Identifier of the shipment to fetch.

        Returns:
            Result wrapping the typed shipment, or a failure when
            extraction or validation fails.

        """
        self.logger.info("Getting WMS shipment info: %s", shipment_id)
        return self._fetch_entity(
            ("shipments", shipment_id),
            ("shipment_id", "tracking_number", "id"),
            m.OracleWms.Shipment,
        )

    def _fetch_entity[EntityT: t.BaseModelType](
        self,
        entity: tuple[str, str],
        identifier_fields: Sequence[str],
        model_cls: type[EntityT],
    ) -> p.Result[EntityT]:
        """Extract one entity record by identifier and validate it once.

        Returns:
            Result wrapping the validated entity, or the extraction failure.

        """
        entity_name, entity_id = entity
        records = self._extract_entity_records(
            entity_name,
            [entity_id],
            identifier_fields,
        )
        if records.failure:
            return r[EntityT].from_failure(records)
        return r[EntityT].ok(model_cls.model_validate(records.value[0]))


__all__: list[str] = ["FlextDbtOracleWmsMetadata"]
