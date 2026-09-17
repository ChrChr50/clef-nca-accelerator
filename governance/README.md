# Repository governance

The complete implementation package is tracked in `agent_setup/`. Its six governing files are protected by `implementation-package.sha256`, which is checked by the same command used in CI.

The package is intentionally retained verbatim rather than copied into multiple locations. Repository-root `AGENTS.md` points all stage work back to that package and the persistent ledger.
