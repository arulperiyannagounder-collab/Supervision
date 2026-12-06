# AutoSight AI Reference Design Analysis

**Stage:** A — reference analysis and design specification  
**Date:** 2026-12-06  
**Status:** Approved direction implemented; automated validation complete; browser inspection blocked

## Reference and interpretation

The supplied image is a compact automotive diagnostics interface shown inside a white page/card. The actual interface is a dark, technical instrument panel: a top-down red wireframe vehicle occupies the center, with restrained amber diagnostic framing and small readouts arranged around it. The visual language is precise, industrial, and cinematic rather than a general-purpose analytics dashboard.

Text in the picture (including “CRITICAL MALFUNCTION”, “SUSPENSION”, and wheel labels) is reference artwork. It is not evidence of AutoSight's real system state, a requested default alert, or verified vehicle diagnosis. AutoSight screens should continue to show only actual application and benchmark data.

The source is a raster screenshot (587 × 462 px, with the interface occupying approximately x=6–479, y=11–390); sampled colors are estimates affected by screenshot compression, antialiasing, and scaling. They should be treated as starting values, not original design tokens.

## Approved light and dark visual pairing

The user approved the ZipRide screenshot as the light-theme reference and the automotive diagnostics screenshot above as the dark-theme reference. ZipRide is used for layout and surface cues, not as a source of ride booking copy or functionality.

### Light theme (ZipRide reference)

| Role | Approximate HEX | Application |
| --- | --- | --- |
| Sidebar / cards | `#FFFFFF` | Clean white navigation rail and elevated work cards |
| Workspace canvas | `#F4F7FA` | Cool, very light gray-blue background |
| Borders | `#DCE5EF` | Fine separators and card outlines |
| Primary text | `#172033` | Deep navy/charcoal headings and controls |
| Secondary text | `#617590` | Muted slate-blue descriptions and metadata |
| Main accent | `#00BD91` | Teal navigation/action emphasis and nominal indicators |
| Secondary action | `#635BFF` | Restrained violet for secondary calls to action/charts |

ZipRide's composition has a fixed white left navigation, a slim white title/status bar, a broad centered content column, a welcome/primary-action panel, grouped tabs and white cards with soft borders/shadows and generous radii. Its active navigation uses a pale gray fill with a strong dark outline and teal icon/label. AutoSight adapts those proportions to its seven engineering routes and actual data: no rider greeting, booking form, chat companion, or synthetic service status is copied. The reference supports a clean sans-serif hierarchy, but does not establish interaction animations.

### Dark theme (automotive reference)

Retain the charcoal instrument canvas, amber separators and telemetry, and red for real fault/severity emphasis as specified in the first palette. Panels stay flat and low-gloss, with angular instrumentation used sparingly. Dark mode does not copy the screenshot's suspension-specific warning text or imply a fault that the application has not returned.

### Shared behavior

The theme control belongs in the shared top bar, is keyboard accessible, and persists the selected light/dark mode. Light mode is the initial default. Route names, health badges, counts, charts and status remain tied to real app state in both themes. Keep responsive navigation, focus outlines, reduced-motion support, and the existing lazy 3D view plus 2D fallback.

## Extracted visual specification

### Palette

| Role | Approximate HEX | Use in reference |
| --- | --- | --- |
| Primary canvas | `#101018` | Near-black charcoal/purple-black field |
| Secondary surface | `#181818` | Dark instrument panels and inset areas |
| Raised/outlined surface | `#201818` | Subtle warm dark surfaces and framing |
| Muted technical text | `#B8B0A0` | Small labels and secondary readouts |
| Primary text | `#E8E0D0` | Readable labels on dark surfaces |
| Engineering amber | `#B87820` | Fine frame lines, headings, bars, ticks |
| Amber highlight | `#E0A03A` | Bright ends of bars and selected indicators |
| Fault red | `#C51B2A` | Vehicle wireframe and fault emphasis |
| Alert red | `#E51D2A` | Strong central warning band |

Red is reserved for fault evidence and high-severity status. Amber carries the general instrument/selection language. Most of the interface remains dark and low contrast; text, boundaries, and meaningful state markers retain sufficient contrast for legibility.

### Surfaces, borders, and composition

- Use a flat, near-black charcoal canvas with subtle texture only where it helps establish an engineering viewport. Do not place a strong grid behind every screen.
- Panels are mostly dark, rectangular, and integrated into the canvas. Their boundaries come from thin amber/dim neutral strokes and separator rules rather than large shadows or translucent glass.
- Use thin angular/cut-corner frame motifs sparingly around the central inspection area and section headers. Keep ordinary data panels square or lightly softened.
- Preserve a clear central visual workspace with dense but small supporting instrumentation on its left, right, and edges. The reference uses asymmetry for metadata while balancing the vehicle itself centrally.
- Maintain compact technical spacing inside readouts, with more open space around the primary vehicle/inspection image. Use consistent alignment, fine rules, and deliberate gutters.

### Typography and hierarchy

- The reference uses compact, uppercase, technical sans-serif labels. Small readouts are narrow and restrained; the main alert is a heavier, wider uppercase face.
- Use the existing Inter/system sans stack for readable interface copy and the existing JetBrains Mono stack for IDs, measurements, timestamps, and compact telemetry. Apply uppercase and letter spacing selectively to short labels, not paragraphs.
- Keep a hierarchy of page title, section label, primary measurement/status, then subdued metadata. Avoid tiny text for actionable content and preserve readable responsive sizing.

### Navigation and icons

- Navigation is not visibly represented in the image, so the screenshot does not prescribe a sidebar geometry. For the existing AutoSight shell, retain the current persistent navigation and route access, but bring its treatment into the image's instrument language: dark field, fine divider, restrained amber active marker, compact technical labels, and consistent line icons.
- Use the existing Lucide icon set with consistent stroke weight and size. Icons should clarify navigation or state; no random emoji, decorative icon clusters, or invented instrument readings.

### Data visualization and technical indicators

- Visible indicators are small horizontal bar meters in the upper left, short numbered/rule-separated readouts on the right, wheel/component labels around the car, and small circular gauges in the lower left.
- There are no conventional charts in the reference. Existing charts should remain data-driven and legible, rendered with restrained amber/neutral tones and red only for real adverse/fault states.
- Use compact technical annotations and thin tick/rule marks. Do not add values, confidence, failure counts, or model status that the application has not actually produced.

### Image treatment and lighting

- The central vehicle is a top-down technical wireframe rendered in red against the nearly black background, with a stronger red horizontal alert strip crossing its center. This is the principal focal point.
- The image uses a sparse field of tiny low-contrast points, thin amber angular outlines, and subtle red bloom around the central fault treatment. Any treatment of AutoSight-owned imagery should preserve image detail and must not imply an unobserved fault.
- The supplied still does not establish that any animation or hover behavior exists. Do not infer motion from the cinematic glow.

### Interaction and motion

- Hover, focus, selected, and transition behavior cannot be observed in a static image. Proposed implementation behavior, subject to approval: brief (about 120–180 ms) border/color changes for navigation and controls; clear keyboard focus; no pulsing or animated critical alert by default; honor `prefers-reduced-motion` and the existing Motion reduced-motion configuration.
- Keep transitions functional and subtle. Avoid decorative scanning sweeps, perpetual particles, large parallax, and motion that competes with inspection evidence.

## Existing frontend architecture inspected

- **Framework/build:** React 19, TypeScript 7, Vite 8, Tailwind CSS 4.
- **Entry/routing:** `frontend/src/main.tsx` mounts `App`; `frontend/src/App.tsx` defines React Router routes with lazy page imports and accessible Suspense loading feedback.
- **Shared shell:** `frontend/src/components/layout/AppShell.tsx` supplies desktop collapsible sidebar, mobile drawer, top telemetry/status bar, route outlet, and Motion transitions.
- **Routes:** `/` Overview; `/dashboard` Command; `/factory` Task Factory; `/explorer` Engine 3D; `/inspect` AI Inspection; `/benchmark` Benchmark Lab; `/reports` Reports & Docs. A catch-all redirects to `/`.
- **Icons/motion/charts/3D:** Lucide React, Motion, Recharts, Three.js, React Three Fiber and Drei are already declared. Existing reports state that the 3D view is deferred/lazy and has a 2D fallback; both must be preserved.
- **API/state:** Shared shell health status is loaded through `useHealth`; page components consume existing API types and contracts. Visual work should not change backend or inference behavior.
- **Current styles:** `frontend/src/index.css` defines Inter and JetBrains Mono stacks, near-black/navy surfaces, cyan focus treatment, a 32 px grid, and shared surface utility classes. Shared shell styling is primarily Tailwind utility classes.
- **Quality documentation:** Existing findings are in `docs/quality/PROJECT_RECONNAISSANCE.md`, `TESTING_STRATEGY.md`, `IMPROVEMENT_BACKLOG.md`, and `FINAL_READINESS_REPORT.md`. Historical baseline in those reports was 51 Python tests; the current pre-change run below discovered 69 passing tests.

## Baseline before any design implementation

No frontend application files were changed during this stage.

| Check | Stage A result |
| --- | --- |
| Git working tree | **BLOCKED / NOT AVAILABLE** — `D:\Projects\Innodata` is not a Git repository; no status or diff baseline can be obtained. Files were inspected without resetting or deleting anything. |
| `rtk npm run build` (`frontend/`) | **PASS** — TypeScript/Vite production build succeeded. Existing output noted a 414.61 kB chart chunk and a 932.77 kB 3D chunk; the latter triggered Vite's >500 kB advisory. |
| `rtk npm run lint` (`frontend/`) | **PASS WITH WARNINGS** — completed with six `react(set-state-in-effect)` warnings in DashboardPage, `useHealth`, BenchmarkPage, TaskFactoryPage, AnimatedCounter, and BenchmarkLabPage. |
| `rtk proxy python -m pytest -q` | **PASS** — 69 passed in 11.50 s. The sandboxed run stalled in Windows TestClient socket setup; rerun with local loopback access allowed completed. |
| Existing quality reports | **REVIEWED** — architecture, testing strategy, backlog and prior readiness findings inspected. |

## Implementation and validation

- Added shared light/dark tokens; light mode defaults to the approved ZipRide direction, and the top-bar control switches themes and persists the choice.
- Applied semantic surface and border tokens across the shared shell, route cards/forms/tables, and technical view containers. Changed shared page headings to show the current route, retaining all seven route definitions.
- Adapted dashboard and benchmark chart colors/tooltips to theme tokens; the synthetic-task fault box uses the current theme accent. The existing 3D viewer observes theme changes and uses teal selection in light mode and amber selection in dark mode.
- Retained the mobile navigation drawer, keyboard focus styling, Motion reduced-motion configuration, API health labels, real benchmark values, lazy 3D loading, and 2D fallback. No dependency or backend change was made.
- `rtk npm run build` — **PASS**. TypeScript and Vite production build succeeded. Existing warning remains: the deferred Three.js chunk is approximately 933 kB minified, above Vite's 500 kB advisory threshold.
- `rtk npm run lint` — **PASS WITH WARNINGS**. Six existing `react(set-state-in-effect)` warnings remain; no new lint warning was introduced by the theme control.
- `rtk proxy python -m pytest -q` — **PASS**, 70 passed in 12.64 s. The suite uses local loopback access for FastAPI TestClient on Windows.
- Route definitions were inspected in source and all seven remain present. **Browser route/theme/responsive inspection is BLOCKED** because the browser adapter reported Chrome unavailable and could not capture the existing browser window. Visual behavior at specific viewport sizes is therefore not claimed as verified.
- The workspace is not a Git repository, so a Git status/diff-based list of changes is unavailable. Source files and existing data were preserved.

**Approval gate:** The user approved the two-reference pairing. The shared visual system has been implemented and automated checks are complete; the only requested validation unavailable in this environment is browser/responsive inspection.
