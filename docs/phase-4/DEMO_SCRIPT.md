# AutoSight AI — 2–3 Minute Hackathon Demo Script

1. **Problem & Hook (20s — Overview `/`)**:
   - Open `http://127.0.0.1:5173`. Point out the tagline: *"See the Fault. Verify the Intelligence."*
   - Explain the core problem: VLM fault-detection demos are hard to trust without controlled benchmarks and leak-free ground truth.
2. **Generate Synthetic Challenges (35s — Task Factory `/factory`)**:
   - Navigate to **Task Factory**. Set count to `6`, select defect types and difficulties, and click **Generate Challenge Batch**.
   - Show the generated engine-bay PNG and the **Authorized Ground Truth** toggle revealing the independent metadata-derived answer and exact bounding-box overlay.
   - Click **Validate All Tasks** to show deterministic schema/bounds/image validation.
3. **Benchmark Workflow (35s — Benchmark Lab `/benchmark`)**:
   - Navigate to **Benchmark Lab**. Select tasks and explain the **Live NVIDIA VLM** vs. **Offline Pipeline Validation** separation (noting that when `NVIDIA_API_KEY` is absent, the system never fabricates accuracy scores).
   - Click **Run** and show the per-task table plus **Download JSON** / **Download CSV** links.
4. **Interactive 3D Engine Explorer (25s — Engine 3D `/explorer`)**:
   - Navigate to **Engine 3D**. Orbit, zoom, click components (`12V Battery`, `Drive Belt`), and select a challenge task to highlight flagged vs. normal parts, then click **Reset Camera**.
5. **Automotive Image Inspection (25s — AI Inspection `/inspect`)**:
   - Navigate to **AI Inspection**. Highlight the mandatory preliminary-observation disclaimer, upload a photo, and explain how the FastAPI gateway securely proxies to NVIDIA NIM and exports a `.md` report.
6. **Command Dashboard & Reports (20s — `/dashboard` & `/reports`)**:
   - Show real task counts, defect distributions, and saved export archives.
