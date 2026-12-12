"""DBT model generation and execution monitoring for the public facade.

Copyright (c) 2026 FLEXT Team. All rights reserved.
src/flext_dbt_oracle_wms/services/generation
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import shlex
from collections.abc import MutableSequence, Sequence

from flext_dbt_oracle_wms import m, p, r, u
from flext_dbt_oracle_wms.services import FlextDbtOracleWmsMetadata


class FlextDbtOracleWmsGeneration(FlextDbtOracleWmsMetadata):
    """DBT model generation and DBT command monitoring operations."""

    def __init__(
        self,
        settings: p.Settings | None = None,
        client: p.DbtOracleWms.Client | None = None,
        service: p.DbtOracleWms.Service | None = None,
    ) -> None:
        """Initialize DBT model facade dependencies cooperatively.

        Args:
            settings: Settings contract forwarded to the base runtime.
            client: Injected WMS client boundary; created lazily when
                omitted.
            service: Injected workflow service boundary; created lazily
                when omitted.

        """
        super().__init__(settings=settings, client=client, service=service)

    def generate_dbt_models_from_wms(
        self,
        inventory_items: Sequence[str] | None = None,
        shipments: Sequence[str] | None = None,
        output_dir: str | None = None,
    ) -> p.Result[p.DbtOracleWms.DbtModelGenerationResult]:
        """Generate DBT model metadata from real entity selections.

        Args:
            inventory_items: Inventory item identifiers selecting the
                items entity; discovery is used when neither selection
                is given.
            shipments: Shipment identifiers selecting the shipments
                entity.
            output_dir: Output directory recorded in the generation
                summary; empty when omitted.

        Returns:
            Result wrapping the generation summary, or a failure from
            discovery, generation, or recommendation.

        """
        self.logger.info("Generating DBT models from Oracle WMS")
        entity_names = self._resolve_entity_names(inventory_items, shipments)
        if entity_names is None:
            discovery_result = self.client.discover_oracle_wms_entities()
            if discovery_result.failure:
                return r[p.DbtOracleWms.DbtModelGenerationResult].from_failure(
                    discovery_result,
                )
            entity_names = discovery_result.value
        generated_models_result = (
            u.DbtOracleWms.ModelBuilder.generate_wms_staging_models(entity_names)
        )
        if generated_models_result.failure:
            return r[p.DbtOracleWms.DbtModelGenerationResult].from_failure(
                generated_models_result,
            )
        recommendations_result = self.service.generate_workflow_recommendations([
            {"entity_name": entity_name} for entity_name in entity_names
        ])
        if recommendations_result.failure:
            return r[p.DbtOracleWms.DbtModelGenerationResult].from_failure(
                recommendations_result,
            )
        generated_models = generated_models_result.value
        return r[p.DbtOracleWms.DbtModelGenerationResult].ok(
            m.DbtOracleWms.DbtModelGenerationResult(
                model_names=tuple(model.name for model in generated_models),
                models_generated=len(generated_models),
                output_dir=output_dir or "",
                recommendation=recommendations_result.value.recommendation,
                status="models_generated",
            ),
        )

    def monitor_dbt_execution(
        self,
        command: str,
        timeout_seconds: int = 300,
    ) -> p.Result[p.DbtOracleWms.DbtExecutionResult]:
        """Run and monitor a real DBT transformation through flext-meltano.

        Args:
            command: Full dbt command line; must start with ``dbt`` and
                use the ``run`` or ``build`` subcommand.
            timeout_seconds: Requested timeout recorded in the execution
                summary.

        Returns:
            Result wrapping the execution summary, or a failure when the
            command is empty, unsupported, or the dbt run fails.

        """
        self.logger.info("Monitoring DBT execution: %s", command)
        command_parts = shlex.split(command)
        if not command_parts:
            return r[p.DbtOracleWms.DbtExecutionResult].fail(
                "DBT command cannot be empty",
            )
        if command_parts[0] != "dbt":
            return r[p.DbtOracleWms.DbtExecutionResult].fail(
                "DBT monitoring requires a command beginning with 'dbt'",
            )
        dbt_subcommand = command_parts[1] if len(command_parts) > 1 else "run"
        if dbt_subcommand not in {"run", "build"}:
            return r[p.DbtOracleWms.DbtExecutionResult].fail(
                "DBT monitoring is implemented only for dbt run/build",
            )
        model_names: MutableSequence[str] = []
        if "--models" in command_parts:
            models_index = command_parts.index("--models")
            model_names = command_parts[models_index + 1 :]
        if "-m" in command_parts:
            models_index = command_parts.index("-m")
            model_names = command_parts[models_index + 1 :]
        execution_result = self.client.transform_with_dbt(
            entity_data={},
            model_names=model_names or None,
        )
        if execution_result.failure:
            return r[p.DbtOracleWms.DbtExecutionResult].from_failure(execution_result)
        command_result = execution_result.value
        return r[p.DbtOracleWms.DbtExecutionResult].ok(
            m.DbtOracleWms.DbtExecutionResult(
                command=command,
                dbt_subcommand=dbt_subcommand,
                requested_timeout_seconds=timeout_seconds,
                transformation=m.DbtOracleWms.TransformationResult(
                    transformed_tables=tuple(command_result.command),
                    requested_models=tuple(model_names),
                    command_result=m.Meltano.CommandExecutionResult.model_validate(
                        command_result,
                        from_attributes=True,
                    ),
                ),
            ),
        )


__all__: list[str] = ["FlextDbtOracleWmsGeneration"]
