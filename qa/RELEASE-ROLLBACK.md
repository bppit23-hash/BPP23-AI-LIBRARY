# Final release candidate and rollback plan
Production baseline: a315b3588dee2a4a2a7af104e0e2f2e3156585d1
Backup ref: backup/production-v23-20261208
Integration evidence: run 47990654386, commit 3fa259cf58f4cc2f42cd853c8c2f62d17fd9e15e, 24/24 passed.
Publication remains NO-GO. Full functional suite added; await 81 tests (24 integration + 57 functional, overlapping). Manual asset and legacy module review, actual Pages path-prefix test, physical device checks, and shared-origin risk decision remain outstanding.
Release only approved command-center payload, not qa or workflow files. Verify main still matches baseline, all 53 original blobs unchanged, and record exact release commit. Use a single reviewed release commit after explicit approval. No Pages settings changes.
Rollback if broken routes, privacy incident, regression or failed deployment: stop rollout, preserve evidence without sensitive data, verify current main and release commit, revert the single release commit using git revert (no force push), review diff and push only after explicit approval. If unrelated commits exist, reconcile rather than reset. Confirm Pages redeployment and original homepage/resources; confirm command-center route removed. Browser local storage persists after rollback; do not clear all origin data because legacy finance data may be lost. Git backup is not offline backup.
No deployment or rollback executed by this plan.

## Build 01.9C.3 RC2
RC1 rollback point: 237437331326b9a07e0cc0f48d1a523ee17bc6c1. Public learning source: 21cf0bb65d4ec79fa41b614662e6ef5039de5462 (180 automated checks passed on feature, not RC2). Eight isolated HTML copies under command-center/public-learning; no raster assets copied. Original legacy files remain unchanged. Analytics and community finance retain synthetic demo. RC2 tests pending; shared origin risk and manual image rights review remain. Publication HOLD; no deployment. Rollback of candidate means selecting RC1, not changing main.
