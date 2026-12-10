# Architecture

[French design document](architecture.md)

## Limits of the proposed architecture

[Original French section](architecture.md#ce-que-cette-architecture-ne-fera-pas)

- The main score excludes undisclosed LLM judges. A judge can be offered as
  a clearly labeled plugin with its own measured calibration.
- The core works offline without telemetry or a mandatory account. Network
  calls require an explicit request. If a hosted arena is ever built, it
  will be a separate service.
- The architecture produces reports. Certification, badges, labels, and
  official thresholds are outside its scope.
- Every additional module must earn its place by making new tasks possible
  or preventing misleading claims.
