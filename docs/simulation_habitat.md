# Simulation and Habitat

Habitat-style simulation is planned as an integration layer rather than a dependency of the core package.

## Intended Simulation Inputs

- RGB-D sensor frames
- Agent pose or odometry
- Occupancy grid
- Candidate frontiers
- Target language goals

## Evaluation Metrics

Recommended metrics:

- Success rate
- SPL or path efficiency
- Planning latency
- Replanning count
- Safety violation rate
- Minimum path clearance
- WTRP sequence stability

## Datasets

HM3D, MP3D, and HM3D-OVON are not included. Download and license them separately according to their providers' terms.

## Current Status

Simulation integration is planned. The current dry-run demo is a toy local example for interface validation only.

