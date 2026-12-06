import { useEffect, useState } from 'react';
import { CheckCircle2, Cpu, Download, Eye, EyeOff, ShieldCheck } from 'lucide-react';
import { api, mediaImageUrl } from '../api/client';
import { EmptyState } from '../components/ui/EmptyState';
import { PageHeader } from '../components/ui/PageHeader';
import { StatusBadge } from '../components/ui/StatusBadge';
import type { DefectType, DifficultyLevel, VisualTask } from '../types/api';

const ALL_DEFECTS: DefectType[] = [
  'missing_bolt',
  'missing_cap',
  'missing_clamp',
  'displaced_hose',
  'misplaced_connector',
  'cracked_belt',
  'damaged_hose',
  'oil_stain',
  'corroded_terminal',
];

const ALL_DIFFICULTIES: DifficultyLevel[] = ['easy', 'medium', 'hard'];

export function TaskFactoryPage({ onTasksChanged }: { onTasksChanged: () => void }) {
  const [count, setCount] = useState(6);
  const [normalRatio, setNormalRatio] = useState(0.25);
  const [baseSeed, setBaseSeed] = useState(2026);
  const [selectedDefects, setSelectedDefects] = useState<DefectType[]>(ALL_DEFECTS);
  const [selectedDiffs, setSelectedDiffs] = useState<DifficultyLevel[]>(ALL_DIFFICULTIES);
  const [generating, setGenerating] = useState(false);
  const [validating, setValidating] = useState(false);
  const [tasks, setTasks] = useState<VisualTask[]>([]);
  const [selectedTask, setSelectedTask] = useState<VisualTask | null>(null);
  const [showGroundTruth, setShowGroundTruth] = useState(false);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadTasks = async () => {
    try {
      const res = await api.listTasks();
      setTasks(res.tasks);
      if (res.tasks.length > 0 && !selectedTask) {
        setSelectedTask(res.tasks[res.tasks.length - 1]);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load tasks');
    }
  };

  useEffect(() => {
    void loadTasks();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const toggleDefect = (d: DefectType) => {
    setSelectedDefects((prev) =>
      prev.includes(d) ? prev.filter((item) => item !== d) : [...prev, d],
    );
  };

  const toggleDiff = (d: DifficultyLevel) => {
    setSelectedDiffs((prev) =>
      prev.includes(d) ? prev.filter((item) => item !== d) : [...prev, d],
    );
  };

  const handleGenerate = async () => {
    if (selectedDiffs.length === 0) {
      setError('Select at least one difficulty level.');
      return;
    }
    setGenerating(true);
    setError(null);
    setStatusMsg(null);
    try {
      const res = await api.generateTasks({
        count,
        defect_types: selectedDefects,
        difficulties: selectedDiffs,
        normal_ratio: normalRatio,
        base_seed: baseSeed,
      });
      setStatusMsg(`Generated and validated ${res.generated_count} synthetic tasks.`);
      await loadTasks();
      if (res.tasks.length > 0) {
        setSelectedTask(res.tasks[0]);
      }
      onTasksChanged();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Generation failed');
    } finally {
      setGenerating(false);
    }
  };

  const handleGeneratePairs = async () => {
    setGenerating(true);
    setError(null);
    setStatusMsg(null);
    try {
      const pairCount = Math.max(1, Math.min(10, Math.ceil(count / 2)));
      const res = await api.generatePairs({
        pair_count: pairCount,
        defect_types: selectedDefects,
        difficulties: selectedDiffs,
        base_seed: baseSeed,
      });
      const passedCount = res.validations.filter((v) => v.valid).length;
      setStatusMsg(
        `Generated ${res.generated_pairs} counterfactual pair(s) (${passedCount}/${res.validations.length} pixel-validated).`,
      );
      await loadTasks();
      if (res.pairs.length > 0) {
        setSelectedTask(res.pairs[0].faulty_task);
      }
      onTasksChanged();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Counterfactual pair generation failed');
    } finally {
      setGenerating(false);
    }
  };

  const handleValidateAll = async () => {
    setValidating(true);
    setError(null);
    try {
      const res = await api.validateAllTasks();
      setStatusMsg(`Batch validation complete: ${res.passed}/${res.total} passed.`);
      await loadTasks();
      onTasksChanged();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Validation failed');
    } finally {
      setValidating(false);
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Product B · Synthetic Pipeline"
        title="Visual Task Factory"
        subtitle="Generate deterministic engine-bay scenes, inject controlled defects, and verify ground truth"
        actions={
          <button
            type="button"
            onClick={handleValidateAll}
            disabled={validating || tasks.length === 0}
            className="inline-flex items-center gap-2 rounded-md border border-line-strong bg-panel-subtle px-3.5 py-2 text-xs font-medium text-slate-200 hover:border-cyan-500/40 disabled:opacity-50"
          >
            <ShieldCheck className="h-4 w-4 text-cyan-400" />
            {validating ? 'Validating...' : 'Validate All Tasks'}
          </button>
        }
      />

      {error && (
        <div className="rounded-lg border border-rose-500/30 bg-rose-500/10 px-4 py-2.5 text-sm text-rose-300">
          {error}
        </div>
      )}
      {statusMsg && (
        <div className="flex items-center gap-2 rounded-lg border border-emerald-500/30 bg-emerald-500/10 px-4 py-2.5 text-sm text-emerald-300">
          <CheckCircle2 className="h-4 w-4 shrink-0" />
          <span>{statusMsg}</span>
        </div>
      )}

      {/* Generator Controls */}
      <section className="surface-panel rounded-lg p-5">
        <div className="grid gap-6 lg:grid-cols-2">
          <div className="space-y-4">
            <div className="grid grid-cols-3 gap-3">
              <div>
                <label className="block font-mono text-[11px] uppercase text-slate-400">
                  Task Count
                </label>
                <input
                  type="number"
                  min={1}
                  max={50}
                  value={count}
                  onChange={(e) => setCount(Math.max(1, Math.min(50, Number(e.target.value) || 1)))}
                  className="mt-1 w-full rounded border border-line-strong bg-sidebar px-3 py-1.5 font-mono text-sm text-slate-100"
                />
              </div>
              <div>
                <label className="block font-mono text-[11px] uppercase text-slate-400">
                  Normal Ratio
                </label>
                <input
                  type="number"
                  min={0}
                  max={1}
                  step={0.05}
                  value={normalRatio}
                  onChange={(e) => setNormalRatio(Math.max(0, Math.min(1, Number(e.target.value) || 0)))}
                  className="mt-1 w-full rounded border border-line-strong bg-sidebar px-3 py-1.5 font-mono text-sm text-slate-100"
                />
              </div>
              <div>
                <label className="block font-mono text-[11px] uppercase text-slate-400">
                  Base Seed
                </label>
                <input
                  type="number"
                  min={0}
                  value={baseSeed}
                  onChange={(e) => setBaseSeed(Number(e.target.value) || 0)}
                  className="mt-1 w-full rounded border border-line-strong bg-sidebar px-3 py-1.5 font-mono text-sm text-slate-100"
                />
              </div>
            </div>

            <div>
              <div className="mb-1.5 font-mono text-[11px] uppercase text-slate-400">
                Difficulty Levels
              </div>
              <div className="flex flex-wrap gap-2">
                {ALL_DIFFICULTIES.map((d) => {
                  const active = selectedDiffs.includes(d);
                  return (
                    <button
                      key={d}
                      type="button"
                      onClick={() => toggleDiff(d)}
                      className={`rounded border px-3 py-1 font-mono text-xs uppercase transition-colors ${
                        active
                          ? 'border-cyan-500/50 bg-cyan-500/15 text-cyan-300'
                          : 'border-line-strong bg-sidebar text-slate-400 hover:text-slate-200'
                      }`}
                    >
                      {d}
                    </button>
                  );
                })}
              </div>
            </div>
          </div>

          <div>
            <div className="mb-1.5 font-mono text-[11px] uppercase text-slate-400">
              Defect Categories ({selectedDefects.length} selected)
            </div>
            <div className="flex flex-wrap gap-1.5">
              {ALL_DEFECTS.map((d) => {
                const active = selectedDefects.includes(d);
                return (
                  <button
                    key={d}
                    type="button"
                    onClick={() => toggleDefect(d)}
                    className={`rounded border px-2.5 py-1 font-mono text-[11px] transition-colors ${
                      active
                        ? 'border-cyan-500/40 bg-cyan-500/10 text-cyan-200'
                        : 'border-line-strong bg-sidebar text-slate-500 hover:text-slate-300'
                    }`}
                  >
                    {d.replace(/_/g, ' ')}
                  </button>
                );
              })}
            </div>
            <div className="mt-5 flex flex-wrap justify-end gap-2">
              <button
                type="button"
                onClick={handleGeneratePairs}
                disabled={generating}
                className="inline-flex items-center gap-2 rounded-md border border-cyan-500/40 bg-cyan-500/10 px-4 py-2 text-sm font-medium text-cyan-200 hover:bg-cyan-500/20 disabled:opacity-50"
              >
                <Cpu className="h-4 w-4" />
                {generating ? 'Synthesizing...' : 'Generate Counterfactual Pairs'}
              </button>
              <button
                type="button"
                onClick={handleGenerate}
                disabled={generating}
                className="inline-flex items-center gap-2 rounded-md bg-cyan-500 px-4 py-2 text-sm font-medium text-slate-950 hover:bg-cyan-400 disabled:opacity-50"
              >
                <Cpu className="h-4 w-4" />
                {generating ? 'Synthesizing Batch...' : 'Generate Challenge Batch'}
              </button>
            </div>
          </div>
        </div>
      </section>

      {/* Generated Task Browser & Authorized Preview */}
      {tasks.length === 0 ? (
        <EmptyState
          title="No synthetic tasks generated yet"
          description="Use the generator above to synthesize engine-bay challenges."
        />
      ) : (
        <div className="grid gap-4 lg:grid-cols-12">
          <div className="surface-panel max-h-[540px] overflow-y-auto rounded-lg p-3 lg:col-span-4">
            <div className="mb-2 px-1 font-mono text-[11px] uppercase text-slate-400">
              Task Queue ({tasks.length})
            </div>
            <div className="space-y-1.5">
              {tasks.map((t) => (
                <button
                  key={t.task_id}
                  type="button"
                  onClick={() => setSelectedTask(t)}
                  className={`flex w-full items-center justify-between rounded border px-3 py-2 text-left text-xs transition-colors ${
                    selectedTask?.task_id === t.task_id
                      ? 'border-cyan-500/40 bg-cyan-500/10 text-slate-100'
                      : 'border-line bg-sidebar text-slate-400 hover:border-slate-700 hover:text-slate-200'
                  }`}
                >
                  <div>
                    <div className="flex items-center gap-1.5 font-mono font-semibold text-slate-200">
                      <span>{t.task_id}</span>
                      {t.pair_id && (
                        <span className="rounded bg-slate-800 px-1.5 py-0.5 text-[9px] text-cyan-300">
                          {t.pair_id} · {t.counterfactual_role}
                        </span>
                      )}
                    </div>
                    <div className="text-[11px] text-slate-500">
                      {t.defect_type.replace(/_/g, ' ')} · {t.difficulty}
                    </div>
                  </div>
                  <StatusBadge tone={t.validation_status === 'passed' ? 'emerald' : 'rose'}>
                    {t.validation_status}
                  </StatusBadge>
                </button>
              ))}
            </div>
          </div>

          {selectedTask && (
            <div className="surface-panel rounded-lg p-5 lg:col-span-8">
              <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <span className="font-mono text-base font-semibold text-slate-100">
                    {selectedTask.task_id}
                  </span>
                  <StatusBadge tone="slate">{selectedTask.question_category}</StatusBadge>
                  <StatusBadge tone="cyan">{selectedTask.difficulty}</StatusBadge>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => setShowGroundTruth((v) => !v)}
                    className="inline-flex items-center gap-1.5 rounded border border-line-strong bg-raised px-3 py-1.5 text-xs text-slate-200 hover:border-cyan-500/40"
                  >
                    {showGroundTruth ? <EyeOff className="h-3.5 w-3.5" /> : <Eye className="h-3.5 w-3.5" />}
                    {showGroundTruth ? 'Hide Ground Truth' : 'Authorized Ground Truth'}
                  </button>
                  <a
                    href={api.exportTaskUrl(selectedTask.task_id)}
                    download
                    className="inline-flex items-center gap-1.5 rounded border border-line-strong bg-raised px-3 py-1.5 text-xs text-slate-200 hover:border-cyan-500/40"
                  >
                    <Download className="h-3.5 w-3.5" />
                    JSON
                  </a>
                </div>
              </div>

              <div className="grid gap-4 md:grid-cols-2">
                <div className="relative overflow-hidden rounded border border-line-strong bg-app">
                  <img
                    src={mediaImageUrl(selectedTask.image)}
                    alt={selectedTask.task_id}
                    className="h-auto w-full object-contain"
                  />
                  {showGroundTruth && selectedTask.bounding_box && (
                    <svg
                      viewBox={`0 0 ${selectedTask.scene_metadata.width} ${selectedTask.scene_metadata.height}`}
                      className="pointer-events-none absolute inset-0 h-full w-full"
                    >
                      <rect
                        x={selectedTask.bounding_box.x}
                        y={selectedTask.bounding_box.y}
                        width={selectedTask.bounding_box.width}
                        height={selectedTask.bounding_box.height}
                        fill="var(--chart-primary-soft)"
                        stroke="var(--app-accent)"
                        strokeWidth={3}
                      />
                    </svg>
                  )}
                </div>

                <div className="space-y-3">
                  <div className="rounded border border-line-strong bg-sidebar p-3">
                    <div className="font-mono text-[10px] uppercase text-slate-400">Question</div>
                    <p className="mt-1 text-sm text-slate-100">{selectedTask.question}</p>
                  </div>

                  {showGroundTruth ? (
                    <div className="space-y-2 rounded border border-cyan-500/30 bg-cyan-500/5 p-3 text-xs">
                      <div className="font-mono text-[10px] uppercase text-cyan-400">
                        Independent Ground Truth
                      </div>
                      <div className="text-slate-200">
                        <span className="text-slate-400">Answer:</span> {selectedTask.ground_truth.answer}
                      </div>
                      <div className="text-slate-200">
                        <span className="text-slate-400">Component:</span> {selectedTask.ground_truth.component}
                      </div>
                      <div className="text-slate-200">
                        <span className="text-slate-400">Location:</span> {selectedTask.ground_truth.location}
                      </div>
                      <div className="text-slate-300">
                        <span className="text-slate-400">Evidence:</span>{' '}
                        {selectedTask.ground_truth.visual_evidence}
                      </div>
                    </div>
                  ) : (
                    <div className="rounded border border-line bg-sidebar p-3 text-xs text-slate-500">
                      Ground truth is hidden by default. Enable Authorized Ground Truth above to inspect
                      expected answers and bounding boxes.
                    </div>
                  )}
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
