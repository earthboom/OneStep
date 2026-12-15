# Find obligations and static references outside the declared review graph

- Date 2026-12-14
- OneStep version 18577d19 with local cross-document impact changes
- Scout, Revise, Code and Review, expanded route
- Kind: problem
- Status: received
- Windows CPython 3.12

## Observation and expectation

The earlier impact check accepted a manifest with an omitted policy revision and a test importing the policy implementation through an undeclared adapter. Both ends of a dependency may be registered without the link between them. Inventory review should distinguish inferred references, unresolved scope and actual evidence.

## Change and verification

Run `python tools/requirement_impact.py benchmarks/examples/discovery/review.json --discover`. The [example](../benchmarks/examples/discovery/review.json) exposes a disagreement at 10 and a path from limits.py through orders.py to checks.py. The [scanner](../tools/requirement_discovery.py) reports the supporting lines and blocks saving a discovery baseline until review. Registering the reference in a disposable copy blocked on the actual conflict. With corrected wording and the missing dependency, the package saved a baseline and the boundary test passed separately.

The [benchmark](../benchmarks/test_discovery.py) ran eleven synthetic scenarios three times per ZIP. The prior version checked only declared relationships. The update found 12 of 12 document or implementation cases and 12 of 12 dependency cases, with no candidates in nine controls. See [data](../benchmarks/results/2026-12-14-discovery.json) and [chart](../benchmarks/results/2026-12-14-discovery.png). A test assumed a fixed order of size and count warnings. Corrected the assertion to check their presence. All 65 packaged requirement tests passed.

K-CODE-DEPENDENCY-DIRECTION informed the provider and consumer paths. R-CODE-ABSENCE-CLAIM-NARROW-SEARCH informed explicit inventory gaps. R-CODE-UE-EVIDENCE-PROXY informed separate execution checks. Engine details and library selection were outside scope.

## Limits

[Discovery](../agents/references/checking-evidence.md#discover-undeclared-requirements-and-dependencies) uses bounded static signals. A clean result cannot establish completeness. Review unmatched language, generated files and dynamic or external relationships separately. Awaiting independent review.
