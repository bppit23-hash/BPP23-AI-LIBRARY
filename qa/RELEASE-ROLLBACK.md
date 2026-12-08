# Final release candidate and rollback plan
Production baseline: a315b3588dee2a4a2a7af104e0e2f2e3156585d1
Backup ref: backup/production-v23-20261208
Integration evidence: run 47990654386, commit 3fa259cf58f4cc2f42cd853c8c2f62d17fd9e15e, 24/24 passed.
Publication remains NO-GO. Full functional suite added; await 81 tests (24 integration + 57 functional, overlapping). Manual asset and legacy module review, actual Pages path-prefix test, physical device checks, and shared-origin risk decision remain outstanding.
Release only approved command-center payload, not qa or workflow files. Verify main still matches baseline, all 53 original blobs unchanged, and record exact release commit. Use a single reviewed release commit after explicit approval. No Pages settings changes.
Rollback if broken routes, privacy incident, regression or failed deployment: stop rollout, preserve evidence without sensitive data, verify current main and release commit, revert the single release commit using git revert (no force push), review diff and push only after explicit approval. If unrelated commits exist, reconcile rather than reset. Confirm Pages redeployment and original homepage/resources; confirm command-center route removed. Browser local storage persists after rollback; do not clear all origin data because legacy finance data may be lost. Git backup is not offline backup.
No deployment or rollback executed by this plan.
