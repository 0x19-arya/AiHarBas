# AstroVision — Edge-AI Human Activity & Protocol Recognition for Zero-G Experiments

**Smart India Hackathon 2026 · Problem Statement ID: 26174 · Team: Nexora**
*Theme: Space Technology · Category: Software*

AstroVision replaces multi-gigabyte onboard video streams from the Bharatiya Antariksh Station (BAS) with **<1.2 kbps structured JSON-L telemetry**, while recognizing astronaut activities and flagging protocol violations in real time.

##  The Problem
On-board experiments stream raw 1080p video to Mission Control, which:
- Saturates limited ISRO/IDSN downlink bandwidth.
- Forces payload scientists to manually inspect hours of footage for compliance.
- Cannot run reliably during communication blackouts.

##  The Solution
An **edge-AI pipeline** that runs on-device (CPU / Jetson-class hardware):

1. **Pose + hand tracking** — MediaPipe extracts 33 body + 21×2 hand landmarks at >30 FPS.
2. **Action & violation logic** — A lightweight geometric classifier maps landmarks to procedural actions (`CONNECTING_CABLE`, `READING_DISPLAY`, `ADJUSTING_DIAL`) and detects protocol breaches (e.g. `HANDS_TOUCHING_VISOR`).
3. **Telemetry** — Each frame is serialized to compact JSON-L with a **microsecond** timestamp and streamed to a ground-station dashboard.

##  Results
| Metric | Value |
|---|---|
| Raw video per clip | ~1374 MB |
| JSON-L telemetry per clip | ~12.9 KB |
| **Bandwidth relief** | **>99.9%** (target >99.8%) |
| Inference | real-time, CPU-only, no GPU |

## Architecture
