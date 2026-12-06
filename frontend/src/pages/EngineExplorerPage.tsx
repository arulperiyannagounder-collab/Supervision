import { Suspense, lazy, useEffect, useMemo, useState } from 'react';
import { Box, Eye, EyeOff, RotateCcw } from 'lucide-react';
import { api, mediaImageUrl } from '../api/client';
import type { ComponentStateStatus, EnginePart3D } from '../components/engine/EngineCanvas3D';
import { ErrorBoundary } from '../components/ui/ErrorBoundary';
import { PageHeader } from '../components/ui/PageHeader';
import { StatusBadge } from '../components/ui/StatusBadge';
import type { VisualTask } from '../types/api';

const EngineCanvas3D = lazy(() => import('../components/engine/EngineCanvas3D'));

function isWebGLAvailable(): boolean {
  try {
    const canvas = document.createElement('canvas');
    return Boolean(
      window.WebGLRenderingContext &&
        (canvas.getContext('webgl') || canvas.getContext('experimental-webgl')),
    );
  } catch {
    return false;
  }
}

const BASE_PARTS: Omit<EnginePart3D, 'status'>[] = [
  {
    id: 'engine_block_1',
    label: 'Engine Block',
    type: 'engine_block',
    position: [0, 0.25, 0],
    size: [2.0, 1.2, 1.5],
    baseColor: '#64748b',
    description: 'Primary cast aluminum/iron cylinder block and valve cover assembly.',
  },
  {
    id: 'cap_1',
    label: 'Filler Cap',
    type: 'cap',
    position: [0.35, 0.92, 0.25],
    size: [0.32, 0.14, 0.32],
    baseColor: '#eab308',
    description: 'Knurled oil/coolant filler cap seated on the top cover.',
  },
  {
    id: 'bolt_1',
    label: 'Mounting Bolt',
    type: 'bolt',
    position: [-0.75, 0.88, -0.55],
    size: [0.16, 0.12, 0.16],
    baseColor: '#cbd5e1',
    description: 'Hexagonal flange fastener securing the valve cover.',
  },
  {
    id: 'battery_1',
    label: '12V Battery',
    type: 'battery',
    position: [-2.0, 0.15, 0.2],
    size: [1.1, 0.95, 0.95],
    baseColor: '#334155',
    description: '12-volt automotive starter battery housing.',
  },
  {
    id: 'battery_terminal_pos',
    label: 'Battery Terminal',
    type: 'battery_terminal',
    position: [-1.75, 0.7, 0.45],
    size: [0.24, 0.2, 0.24],
    baseColor: '#ef4444',
    description: 'Positive battery post and terminal clamp.',
  },
  {
    id: 'belt_1',
    label: 'Drive Belt',
    type: 'belt',
    position: [1.35, 0.2, 0],
    size: [0.22, 1.05, 1.2],
    baseColor: '#1e293b',
    description: 'Serpentine drive belt routing across accessory pulleys.',
  },
  {
    id: 'hose_1',
    label: 'Coolant Hose',
    type: 'hose',
    position: [0.1, -0.1, 1.2],
    size: [1.9, 0.26, 0.28],
    baseColor: '#475569',
    description: 'Reinforced rubber coolant transfer hose.',
  },
  {
    id: 'clamp_1',
    label: 'Hose Clamp',
    type: 'clamp',
    position: [-0.55, -0.1, 1.2],
    size: [0.16, 0.32, 0.34],
    baseColor: '#cbd5e1',
    description: 'Metallic worm-gear clamp securing the coolant hose.',
  },
  {
    id: 'connector_1',
    label: 'Electrical Connector',
    type: 'connector',
    position: [1.1, -0.1, 1.15],
    size: [0.38, 0.24, 0.3],
    baseColor: '#3b82f6',
    description: 'Multi-pin automotive wiring harness connector.',
  },
];

export function EngineExplorerPage() {
  const [tasks, setTasks] = useState<VisualTask[]>([]);
  const [selectedTaskId, setSelectedTaskId] = useState<string>('');
  const [selectedPartId, setSelectedPartId] = useState<string | null>('engine_block_1');
  const [resetSignal, setResetSignal] = useState(0);
  const [showGT, setShowGT] = useState(false);
  const webglOk = useMemo(() => isWebGLAvailable(), []);

  useEffect(() => {
    void (async () => {
      try {
        const res = await api.listTasks();
        setTasks(res.tasks);
        if (res.tasks.length > 0) {
          setSelectedTaskId(res.tasks[0].task_id);
        }
      } catch {
        // Explorer still works with procedural base parts if backend has 0 tasks
      }
    })();
  }, []);

  const activeTask = useMemo(
    () => tasks.find((t) => t.task_id === selectedTaskId) || null,
    [tasks, selectedTaskId],
  );

  const parts: EnginePart3D[] = useMemo(() => {
    const flaggedCompId = activeTask?.defect_metadata?.component_id;
    return BASE_PARTS.map((bp) => {
      let status: ComponentStateStatus = activeTask ? 'normal' : 'unknown';
      if (activeTask?.defect_present && flaggedCompId) {
        if (
          bp.id === flaggedCompId ||
          (flaggedCompId.startsWith('bolt_') && bp.type === 'bolt') ||
          (flaggedCompId.startsWith('battery_terminal') && bp.type === 'battery_terminal')
        ) {
          status = 'flagged';
        }
      }
      return { ...bp, status };
    });
  }, [activeTask]);

  const selectedPart = parts.find((p) => p.id === selectedPartId) || parts[0];

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="3D Inspection & Challenge Explorer"
        title="Engine Explorer"
        subtitle="Simplified procedural 3D engine-bay representation paired with 2D synthetic challenge inspection"
        actions={
          <button
            type="button"
            onClick={() => setResetSignal((s) => s + 1)}
            className="inline-flex items-center gap-1.5 rounded border border-line-strong bg-panel-subtle px-3 py-1.5 text-xs text-slate-200 hover:border-cyan-500/40"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            Reset Camera
          </button>
        }
      />

      <div className="grid gap-4 lg:grid-cols-12">
        {/* 3D Viewport */}
        <section className="surface-panel flex flex-col rounded-lg p-4 lg:col-span-7">
          <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2 text-xs font-medium text-slate-200">
              <Box className="h-4 w-4 text-cyan-400" />
              Interactive 3D Engine Bay (Drag to Orbit · Scroll to Zoom · Click Part)
            </div>
            <div className="flex items-center gap-2 text-[10px] font-mono">
              <StatusBadge tone="slate">Normal</StatusBadge>
              <StatusBadge tone="amber">Flagged Defect</StatusBadge>
              <StatusBadge tone="cyan">Selected</StatusBadge>
            </div>
          </div>

          <div className="h-[360px] w-full overflow-hidden rounded-lg border border-line bg-app">
            {webglOk ? (
              <ErrorBoundary
                fallbackTitle="3D Viewport Fallback"
                fallbackMessage="WebGL rendering failed. Use the component selector buttons on the right."
              >
                <Suspense
                  fallback={
                    <div className="flex h-full items-center justify-center font-mono text-xs text-slate-500">
                      Loading 3D Engine Explorer...
                    </div>
                  }
                >
                  <EngineCanvas3D
                    parts={parts}
                    selectedId={selectedPartId}
                    onSelect={setSelectedPartId}
                    resetSignal={resetSignal}
                  />
                </Suspense>
              </ErrorBoundary>
            ) : (
              <div className="flex h-full flex-col items-center justify-center p-6 text-center text-xs text-slate-400">
                <p className="font-semibold text-amber-300">WebGL Unavailable</p>
                <p className="mt-1">Select components from the side panel to inspect metadata.</p>
              </div>
            )}
          </div>
          <p className="mt-2 text-[11px] text-slate-500">
            Note: Simplified procedural geometry for interactive component &amp; defect mapping.
          </p>
        </section>

        {/* Component Metadata & Task Context */}
        <section className="surface-panel space-y-4 rounded-lg p-4 lg:col-span-5">
          <div>
            <label className="block font-mono text-[10px] uppercase text-slate-400">
              Overlay Defect State from Challenge Task
            </label>
            <select
              value={selectedTaskId}
              onChange={(e) => setSelectedTaskId(e.target.value)}
              className="mt-1 w-full rounded border border-line-strong bg-sidebar px-3 py-1.5 font-mono text-xs text-slate-200"
            >
              {tasks.length === 0 && <option value="">No tasks loaded</option>}
              {tasks.map((t) => (
                <option key={t.task_id} value={t.task_id}>
                  {t.task_id} — {t.defect_type.replace(/_/g, ' ')} ({t.difficulty})
                </option>
              ))}
            </select>
          </div>

          <div>
            <div className="mb-1.5 font-mono text-[10px] uppercase text-slate-400">
              Engine Components
            </div>
            <div className="flex flex-wrap gap-1.5">
              {parts.map((p) => (
                <button
                  key={p.id}
                  type="button"
                  onClick={() => setSelectedPartId(p.id)}
                  className={`rounded border px-2.5 py-1 text-[11px] transition-colors ${
                    selectedPartId === p.id
                      ? 'border-cyan-500/50 bg-cyan-500/15 text-cyan-200'
                      : p.status === 'flagged'
                        ? 'border-amber-500/40 bg-amber-500/10 text-amber-200'
                        : 'border-line bg-sidebar text-slate-400 hover:text-slate-200'
                  }`}
                >
                  {p.label}
                </button>
              ))}
            </div>
          </div>

          {selectedPart && (
            <div className="rounded border border-line bg-sidebar p-3.5 text-xs">
              <div className="flex items-center justify-between">
                <span className="font-semibold text-slate-100">{selectedPart.label}</span>
                <StatusBadge
                  tone={
                    selectedPart.status === 'flagged'
                      ? 'amber'
                      : selectedPart.status === 'normal'
                        ? 'emerald'
                        : 'slate'
                  }
                >
                  {selectedPart.status}
                </StatusBadge>
              </div>
              <p className="mt-1.5 text-slate-400">{selectedPart.description}</p>
            </div>
          )}

          {activeTask && (
            <div className="space-y-2 rounded border border-line bg-sidebar p-3.5 text-xs">
              <div className="flex items-center justify-between">
                <span className="font-mono font-semibold text-slate-200">
                  2D Challenge: {activeTask.task_id}
                </span>
                <button
                  type="button"
                  onClick={() => setShowGT((v) => !v)}
                  className="inline-flex items-center gap-1 text-[11px] text-cyan-300 hover:underline"
                >
                  {showGT ? <EyeOff className="h-3 w-3" /> : <Eye className="h-3 w-3" />}
                  {showGT ? 'Hide GT' : 'Inspect GT'}
                </button>
              </div>
              <p className="text-slate-300">{activeTask.question}</p>
              <div className="relative overflow-hidden rounded border border-line">
                <img
                  src={mediaImageUrl(activeTask.image)}
                  alt={activeTask.task_id}
                  className="h-auto w-full object-contain"
                />
                {showGT && activeTask.bounding_box && (
                  <svg
                    viewBox={`0 0 ${activeTask.scene_metadata.width} ${activeTask.scene_metadata.height}`}
                    className="pointer-events-none absolute inset-0 h-full w-full"
                  >
                    <rect
                      x={activeTask.bounding_box.x}
                      y={activeTask.bounding_box.y}
                      width={activeTask.bounding_box.width}
                      height={activeTask.bounding_box.height}
                      fill="rgba(245,158,11,0.16)"
                      stroke="#f59e0b"
                      strokeWidth={3}
                    />
                  </svg>
                )}
              </div>
              {showGT && (
                <div className="text-[11px] text-amber-200">
                  GT Answer: <span className="font-mono">{activeTask.ground_truth.answer}</span>
                </div>
              )}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
