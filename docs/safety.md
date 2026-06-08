# Safety Boundary

MPCViz is an offline visualization and reporting tool for MPC/NMPC logs.

It is not:

- A real-time controller.
- A hardware driver or hardware abstraction layer.
- A safety interlock, alarm system, or emergency stop.
- A certification tool for controller safety.
- A replacement for engineering review, plant validation, or formal verification.

## Operational Guidance

- Use MPCViz only with completed or recorded runs.
- Do not connect MPCViz directly to actuators, robots, vehicles, plants, or industrial equipment.
- Treat all plots as diagnostic aids, not proof of safe behavior.
- Validate controller behavior with appropriate simulation, test, review, and safety processes outside MPCViz.

## Input Handling

MPCViz should treat JSONL, CSV, and NPZ files as untrusted input. Importers should parse data, validate shapes and fields, and avoid executing file contents. The NPZ loader disables pickle/object arrays and rejects structured mappings that would require pickle support.
