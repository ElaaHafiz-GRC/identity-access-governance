# Access certification

## Business question

Can a finance manager certify a payment maker who can approve the same payment?

## Walkthrough

Attempt to certify Avery. Revoke Checker with a reason, then certify Maker. Filter by incompatible pairs and inspect directory scope. Move Avery to Reader, simulate an exit and onboard again.

## Decision logic

Count enabled identities with at least one exposure once. Dormant begins at 90 idle days. A grant outside its role team is excessive. Disabled accounts retain assigned-role visibility. Privilege alone calls for manager review. Other flags block certification. Revocation changes entitlement membership and recomputes the flags. Only the last disposition counts toward certified totals.

## Challenge the conclusion

AD.json and Entra.json are imported build fixtures keyed to seed IDs, not directory connectors. Additional business grants illustrate conflicts. A joiner reactivates a disabled record. The workspace simulates manager review. Registers retain campaign-level grant records independently.

## References

[NIST CSF 2.0](https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf) PR.AA-05 covers permissions management including least privilege and separation of duties.

References identify relevant subject matter. The policy thresholds, scoring weights, record associations and scenarios are original illustrations. They do not constitute framework equivalence or an assurance opinion.

## Reproduce

Run the [setup and tests](README.md). [Workspace implementation](workspace.tsx) · [Persistent register logic](domain.py) · [Scenario assertions](scenario_test.py) · [Example deliverable](case-report.pdf)
