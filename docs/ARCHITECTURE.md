# Code map
Follow [the diagrams](../ARCHITECTURE.md). The host enters through infralab/cli.py. The portal owns SQLite. Test policy in tests/unit and container boundaries in tests/integration.

infralab/topology.py compares the resolved Compose model and running containers against the same membership and loopback policy. infralab/probe.py uses only the Python standard library and runs inside disposable containers. tests/integration/test_nginx.py exercises native process routing without modifying system configuration.
