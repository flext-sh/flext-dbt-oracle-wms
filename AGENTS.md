# AGENTS.md — flext-dbt-oracle-wms

Law: `~/.agents/rules/law.md`. Workspace contract: the branch-matched
[FLEXT root](https://github.com/flext-sh/flext/blob/0.12.0-dev/AGENTS.md)
(`../AGENTS.md` inside the workspace). This file holds only this package's facts.

**Package:** `flext_dbt_oracle_wms` · deps: `flext-core`, `flext-meltano`,
`flext-oracle-wms`

## Overview

Oracle WMS data transformation with dbt. Thin driver over `flext-meltano` dbt runner
(ADR-006).

## Structure

```text
src/flext_dbt_oracle_wms/
├── api.py cli.py     # FlextDbtOracleWms + CLI
├── base.py
├── services/         # base.py, metadata.py, models.py, workflow.py
├── _utilities/client.py
├── constants.py typings.py protocols.py models.py utilities.py   # AUTO-GENERATED facets
```

## Code Map

| Symbol                      | Kind  | Location               | Role                             |
| --------------------------- | ----- | ---------------------- | -------------------------------- |
| `FlextDbtOracleWms`         | class | `api.py`               | facade                           |
| `FlextDbtOracleWmsWorkflow` | class | `services/workflow.py` | `run_oracle_wms_to_dbt_workflow` |

## Conventions (specific to this package)

- Workflow branches between model generation and optional transformations, returning a
  typed `WorkflowResult`. Connection profile is a typed `m.DbtOracleWms.*` model.
- WMS access via `flext-oracle-wms`.
- Config/settings canonical pattern: ADR-005 (SSOT) and ADR-024 (DI config contract).
- Codemod governance (ast-grep + make mod): ADR-014.

## Commands

```bash
make check
make tests # tests/{unit,data_quality,marts,staging}
```
