---
title: "Compatibility and support policy"
description: "Python support, stable entry points and validation expectations."
---

## Runtime

RacerAPI declares Python \`>=3.11,<4.0\`. The CI matrix validates Python 3.11, 3.12, 3.13 and 3.14. A declared version range is not a guarantee that every future interpreter release has already been tested.

## Stable entry points

- Package-level \`racerapi.create_app\`
- \`racerapi\` CLI command
- Settings aliases documented in the configuration contract
- Module layout and extension hooks documented in the public contracts
- Shared domain exception and response contracts

## Change discipline

Changes to documented contracts require tests, documentation updates and a changelog entry. Breaking changes require an explicit major-version release and migration notes. Generated project templates must follow the same supported contracts as the framework runtime.
