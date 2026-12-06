# AutoSight AI — Known Issues (Phase 3)

Only genuine unresolved items are recorded below:

1. **Live NVIDIA VLM Inference Not Executed in Current Environment**
   - **Cause:** `NVIDIA_API_KEY` is not set in the current environment.
   - **Impact:** Live multimodal inference and real-photo VLM inspection could not be exercised against NVIDIA NIM in this session; offline validation and error-handling paths were verified instead.

2. **Browser Console 404 for Default Browser Icon Probe**
   - **Cause:** Headless Microsoft Edge logged a single `404 (Not Found)` console message during navigation (standard `/favicon.ico` probe when serving Vite dev mode).
   - **Impact:** Cosmetic only; all application routes, API calls, and static generated images loaded with HTTP 200.

3. **Workspace Is Not Initialized as a Git Repository**
   - **Cause:** No `.git` directory exists in `D:\Projects\Innodata`.
   - **Impact:** `git status` could not track file history; `.gitignore` and `.env.example` are in place for repository initialization when authorized.
