# AutoSight AI — 3-Minute Hackathon Demo Script

1. **Hook (20s)**: "Visual AI models often look impressive on real photos until you test whether they actually see missing bolts, cracked belts, or corroded terminals—and whether they can localize them. Meet **AutoSight AI**: *See the Fault. Verify the Intelligence.*"
2. **Overview Dashboard (25s)**: Open `Dashboard Overview`. Show the live/offline NVIDIA status pill, total challenges, normal vs. defective balance, and defect distribution.
3. **Visual Task Factory (45s)**: Navigate to `Generate Challenges`. Select 12 tasks across all 9 defect types and 3 difficulty levels, click **Generate & Validate Challenge Package**, and show 12/12 passing deterministic validation.
4. **Challenge Explorer & Independent Ground Truth (35s)**: Open `Challenge Explorer`. Show a task with ground truth hidden (blind mode), then toggle **Authorized Ground-Truth Inspection View** to reveal the exact bounding box overlay, quadrant, and metadata-derived answer.
5. **AI Benchmark Evaluation & Analytics (35s)**: Open `AI Benchmark Evaluation`. Run evaluation (Live NVIDIA VLM if configured, or Offline Pipeline Validation) and show `Results and Reports` with detection, classification, component, and IoU localization metrics plus CSV/JSON export.
6. **Product A — Automotive Inspection Assistant (20s)**: Open `Automotive Inspection`, highlight the mandatory safety disclaimer, upload an engine image, and show the structured preliminary visual report.
