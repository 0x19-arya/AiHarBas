## 🗺️ MVP vs. Production Architecture
*This repo is the **Phase 1 MVP** (proof of concept). The full architecture in our presentation (Slide 3) is the **Phase 2 roadmap**.*

| Feature | Phase 1 (This Repo) | Phase 2 (PPT Vision) |
| :--- | :--- | :--- |
| **Vision** | MediaPipe Pose/Hands (rule-based) | INT8 YOLOv8n + Causal State Transformer |
| **Logic** | Geometric distance rules | Neuro-Symbolic State Machine + Graph Memory |
| **Dashboard** | Streamlit (web) | PyQt6 + GStreamer (native edge UI) |
| **Deploy** | Local Python / CPU | Jetson Nano / TensorRT INT8 |

