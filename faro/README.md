# FARO · Independent numeric audit

Extract from the CP068 synthetic supplier-comparison module. The standalone sample keeps the original validation functions and removes unrelated provider and task-ledger dependencies.

Input: synthetic JSON → strict parser → eligibility checks → deterministic ranking → source SHA-256 and evidence IDs.

Use `audit_offers(bytes)` with the included fixture. Amounts are integer cents. No model calls, payments or real supplier data. Tests in `../tests/`.
