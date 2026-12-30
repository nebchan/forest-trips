# forest-trips

Engineered, tested, pre-authorised containment for a fictional e-commerce company, Forest, built the way process plants build safety trips.

This repository accompanies the four part series on [gitm.network](https://gitm.network):

1. **Hazards, requirements and the C&E matrix** (this release): the cyber HAZOP, the containment requirements and the cause and effect matrix as code.
2. **Build**: sensors on CloudTrail, VPC Flow Logs and GuardDuty, an EventBridge and Lambda logic solver, and final elements in IAM, EC2 and VPC.
3. **FAT and SAT**: replay testing of every cause against the logic, then testing to the final element in a live account.
4. **Operate**: bypass management, proof testing, management of change and trip review.

Forest is fictional. Its time budgets, thresholds and integrity levels are engineering assumptions made for the demonstration.

## The matrix is the source of truth

`matrix/cause-and-effect.yaml` defines every cause, final element and containment function. The logic solver, the test harness and the bypass register all read it. Nothing in production is configured by hand.

```bash
pip install pyyaml pytest
python tools/matrix.py validate   # design rules: voting, independence, response time
python tools/matrix.py render     # the C&E matrix as a markdown table
python -m pytest tests
```

The validator enforces Forest's design rules:

- every function's voting matches its causes, and the vote is achievable
- votes across more than one cause draw on independent telemetry, or carry a written justification
- the required response time is no more than half the attack safety time
- every function drives at least one safety-related final element (forensics alone is not containment)
- a bypass is only permitted with written conditions

## Status

Part 1: design issued for review. No AWS resources are deployed yet.
