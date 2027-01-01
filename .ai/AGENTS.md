**EN** | [RU](/.ai/AGENTS.ru.md)

# AGENTS.md — olist-lakehouse-core

The contract for every coding agent in this repository: the shared core: the contract of the raw tables, the CSV check and the portable dbt package.
It is a part of [Olist Lakehouse](https://github.com/dataengy/olist-lakehouse) and works when cloned alone. The full rules
are in the parent: [`AGENTS.md`](https://github.com/dataengy/olist-lakehouse/blob/main/.ai/AGENTS.md) and the [constitution](https://github.com/dataengy/olist-lakehouse/blob/main/specs/constitution.md).

## Read first

- [`README.md`](/README.md): what is here, its status and how to run it.
- [`specs/001-shared-core/spec.md`](/specs/001-shared-core/spec.md): what is to be built; its header says whether the owner approved it.

## Only here

- The tests run on DuckDB only, every setup runs the same SQL elsewhere. Before a pull request run the commit on ClickHouse too (`core_on_clickhouse.sh` of the plugin) or write *not verified on ClickHouse*.
- Nothing that depends on a stack belongs here: no adapter settings, no SQL of one warehouse.
- A pull request names the columns of the marts whose values change. Setups decide by it when to move their pin.

## Rules

1. **Spec first.** No code, Compose file or infrastructure without a spec the owner approved. Unknowns are `[NEEDS CLARIFICATION: …]` in the spec, not guesses.
2. **Two languages.** `README.md`, `docs/**`, every `spec.md` and this file have a Russian twin, changed in the same commit. Check with the script of the parent: `python3 <parent>/scripts/docs_check.py <this clone>`.
3. **Settings** come from `.env` only, without defaults in code. Secrets and data never enter git.
4. **Proof.** `make test` passes before every commit; `make help` lists the commands. What was not run is marked *not verified*.
5. **Git.** Feature branches, Conventional Commits with the spec number (`feat(001): …`). Commit after every finished task and push straight away. The owner merges, tags and moves pins.

## Way of working

Spec-Driven Development decides what is built, [Superpowers](https://github.com/obra/superpowers) how it is built and
proven, [Ponytail](https://github.com/DietrichGebert/ponytail) how much. In Claude Code `.claude/settings.json` offers both
plugins and `olist`, the plugin of the parent: start with its skill `olist:sdd`.

**EN** | [RU](/.ai/AGENTS.ru.md)
