import { useEffect, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { AlertTriangle, FlaskConical, Play } from 'lucide-react';
import { api } from '../api/client';
import { EmptyState } from '../components/ui/EmptyState';
import { PageHeader } from '../components/ui/PageHeader';
import { StatusBadge } from '../components/ui/StatusBadge';
import type {
  BenchmarkSummary,
  EvaluationMode,
  EvaluationResult,
  HealthResponse,
  VisualTask,
} from '../types/api';

export function BenchmarkLabPage({
  health,
  onRunCompleted,
}: {
  health: HealthResponse | null;
  onRunCompleted: () => void;
}) {
  const [tasks, setTasks] = useState<VisualTask[]>([]);
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [mode, setMode] = useState<EvaluationMode>(
    health?.nvidia_ready ? 'live_nvidia' : 'offline_validation',
  );
  const [running, setRunning] = useState(false);
  const [summary, setSummary] = useState<BenchmarkSummary | null>(null);
  const [results, setResults] = useState<EvaluationResult[]>([]);
  const [exportFiles, setExportFiles] = useState<{ json?: string; csv?: string }>({});
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setMode(health?.nvidia_ready ? 'live_nvidia' : 'offline_validation');
  }, [health?.nvidia_ready]);

  useEffect(() => {
    void (async () => {
      try {
        const [tRes, bRes] = await Promise.all([api.listTasks(), api.listBenchmarkResults()]);
        setTasks(tRes.tasks);
        setSelectedIds(tRes.tasks.slice(0, 6).map((t) => t.task_id));
        if (bRes.latest) {
          setSummary(bRes.latest.summary);
          setResults(bRes.latest.results ?? []);
          setExportFiles({
            json: bRes.latest.filename,
            csv: bRes.latest.csv_filename ?? undefined,
          });
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load benchmark state');
      }
    })();
  }, []);

  const toggleTask = (id: string) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id],
    );
  };

  const handleRun = async () => {
    if (selectedIds.length === 0) {
      setError('Select at least one task to evaluate.');
      return;
    }
    setRunning(true);
    setError(null);
    try {
      const res = await api.runBenchmark({ task_ids: selectedIds, mode });
      setSummary(res.summary);
      setResults(res.results);
      setExportFiles({ json: res.json_file, csv: res.csv_file });
      onRunCompleted();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Benchmark run failed');
    } finally {
      setRunning(false);
    }
  };

  const diffChart = summary
    ? Object.entries(summary.by_difficulty).map(([difficulty, val]) => ({
        difficulty,
        accuracyPct: Number((val.accuracy * 100).toFixed(1)),
      }))
    : [];

  const defectChart = summary
    ? Object.entries(summary.by_defect_type).map(([defect, val]) => ({
        defect: defect.replace(/_/g, ' '),
        accuracyPct: Number((val.accuracy * 100).toFixed(1)),
      }))
    : [];

  const taskMap = Object.fromEntries(tasks.map((t) => [t.task_id, t]));

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Model Verification Engine"
        title="Benchmark Laboratory"
        subtitle="Run NVIDIA VLM evaluations or offline schema validation and inspect per-task scoring"
      />

      {!health?.nvidia_ready && (
        <div className="flex items-start gap-3 rounded-lg border border-amber-500/30 bg-amber-500/10 px-4 py-3 text-xs text-amber-200">
          <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-400" />
          <div>
            <span className="font-semibold">Live NVIDIA inference unavailable:</span>{' '}
            {health?.nvidia_status_message || 'NVIDIA_API_KEY not configured.'} Offline validation
            checks structural &amp; ground-truth integrity without fabricating model scores.
          </div>
        </div>
      )}

      {error && (
        <div className="rounded-lg border border-rose-500/30 bg-rose-500/10 px-4 py-2.5 text-sm text-rose-300">
          {error}
        </div>
      )}

      {/* Run Controls */}
      <section className="surface-panel rounded-lg p-5">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex flex-wrap items-center gap-3">
            <label className="flex items-center gap-2 text-xs text-slate-200">
              <input
                type="radio"
                name="evalMode"
                checked={mode === 'live_nvidia'}
                disabled={!health?.nvidia_ready}
                onChange={() => setMode('live_nvidia')}
              />
              <span>Live NVIDIA VLM</span>
            </label>
            <label className="flex items-center gap-2 text-xs text-slate-200">
              <input
                type="radio"
                name="evalMode"
                checked={mode === 'offline_validation'}
                onChange={() => setMode('offline_validation')}
              />
              <span>Offline Pipeline Validation</span>
            </label>
          </div>

          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setSelectedIds(tasks.map((t) => t.task_id))}
              className="rounded border border-line-strong bg-raised px-3 py-1.5 text-xs text-slate-300 hover:border-slate-500"
            >
              Select All ({tasks.length})
            </button>
            <button
              type="button"
              onClick={handleRun}
              disabled={running || tasks.length === 0}
              className="inline-flex items-center gap-2 rounded-md bg-cyan-500 px-4 py-2 text-sm font-medium text-slate-950 hover:bg-cyan-400 disabled:opacity-50"
            >
              <Play className="h-4 w-4" />
              {running ? 'Running...' : `Run on ${selectedIds.length} Tasks`}
            </button>
          </div>
        </div>

        {tasks.length > 0 && (
          <div className="mt-4 flex flex-wrap gap-1.5">
            {tasks.map((t) => {
              const selected = selectedIds.includes(t.task_id);
              return (
                <button
                  key={t.task_id}
                  type="button"
                  onClick={() => toggleTask(t.task_id)}
                  className={`rounded border px-2 py-1 font-mono text-[11px] ${
                    selected
                      ? 'border-cyan-500/40 bg-cyan-500/15 text-cyan-200'
                      : 'border-line bg-sidebar text-slate-500'
                  }`}
                >
                  {t.task_id}
                </button>
              );
            })}
          </div>
        )}
      </section>

      {!summary || results.length === 0 ? (
        <EmptyState
          title="No benchmark run loaded"
          description="Select tasks above and click Run to execute evaluation."
        />
      ) : (
        <>
          {/* Summary Strip */}
          <div className="grid grid-cols-2 gap-4 sm:grid-cols-5">
            <div className="surface-panel rounded-lg p-4">
              <div className="font-mono text-[10px] uppercase text-slate-400">Total Tasks</div>
              <div className="mt-1 text-xl font-semibold text-slate-100">{summary.total_tasks}</div>
            </div>
            <div className="surface-panel rounded-lg p-4">
              <div className="font-mono text-[10px] uppercase text-slate-400">API Succeeded</div>
              <div className="mt-1 text-xl font-semibold text-cyan-300">{summary.evaluated_tasks}</div>
            </div>
            <div className="surface-panel rounded-lg p-4">
              <div className="font-mono text-[10px] uppercase text-slate-400">API Failures / Offline</div>
              <div className="mt-1 text-xl font-semibold text-amber-300">{summary.api_failures}</div>
            </div>
            <div className="surface-panel rounded-lg p-4">
              <div className="font-mono text-[10px] uppercase text-slate-400">Overall Accuracy</div>
              <div className="mt-1 text-xl font-semibold text-slate-100">
                {summary.overall_accuracy !== null ? `${(summary.overall_accuracy * 100).toFixed(1)}%` : 'N/A'}
              </div>
            </div>
            <div className="surface-panel rounded-lg p-4">
              <div className="font-mono text-[10px] uppercase text-slate-400">Avg Latency</div>
              <div className="mt-1 text-xl font-semibold text-slate-100">
                {summary.avg_latency_ms !== null ? `${summary.avg_latency_ms.toFixed(0)} ms` : 'N/A'}
              </div>
            </div>
          </div>

          {/* Detection Confusion Matrix & Rates */}
          <div className="grid grid-cols-2 gap-4 sm:grid-cols-5">
            <div className="surface-panel rounded-lg p-4">
              <div className="font-mono text-[10px] uppercase text-slate-400">Precision</div>
              <div className="mt-1 text-lg font-semibold text-cyan-300">
                {summary.precision != null ? `${(summary.precision * 100).toFixed(1)}%` : 'N/A'}
              </div>
            </div>
            <div className="surface-panel rounded-lg p-4">
              <div className="font-mono text-[10px] uppercase text-slate-400">Recall</div>
              <div className="mt-1 text-lg font-semibold text-cyan-300">
                {summary.recall != null ? `${(summary.recall * 100).toFixed(1)}%` : 'N/A'}
              </div>
            </div>
            <div className="surface-panel rounded-lg p-4">
              <div className="font-mono text-[10px] uppercase text-slate-400">F1-Score</div>
              <div className="mt-1 text-lg font-semibold text-emerald-400">
                {summary.f1_score != null ? `${(summary.f1_score * 100).toFixed(1)}%` : 'N/A'}
              </div>
            </div>
            <div className="surface-panel rounded-lg p-4">
              <div className="font-mono text-[10px] uppercase text-slate-400">False Positive Rate</div>
              <div className="mt-1 text-lg font-semibold text-amber-300">
                {summary.false_positive_rate != null
                  ? `${(summary.false_positive_rate * 100).toFixed(1)}%`
                  : 'N/A'}
              </div>
            </div>
            <div className="surface-panel rounded-lg p-4">
              <div className="font-mono text-[10px] uppercase text-slate-400">False Negative Rate</div>
              <div className="mt-1 text-lg font-semibold text-rose-300">
                {summary.false_negative_rate != null
                  ? `${(summary.false_negative_rate * 100).toFixed(1)}%`
                  : 'N/A'}
              </div>
            </div>
          </div>

          {/* Breakdown Charts (only when live evaluations exist) */}
          {summary.evaluated_tasks > 0 && (
            <div className="grid gap-4 lg:grid-cols-2">
              <div className="surface-panel rounded-lg p-5">
                <h3 className="mb-3 text-sm font-semibold text-slate-200">Accuracy by Difficulty (%)</h3>
                <div className="h-56 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={diffChart}>
                      <CartesianGrid strokeDasharray="3 3" stroke="var(--chart-grid)" />
                      <XAxis dataKey="difficulty" tick={{ fill: '#94a3b8', fontSize: 12 }} />
                      <YAxis domain={[0, 100]} tick={{ fill: '#94a3b8', fontSize: 11 }} />
                      <Tooltip />
                      <Bar dataKey="accuracyPct" fill="var(--chart-primary)" radius={[3, 3, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
              <div className="surface-panel rounded-lg p-5">
                <h3 className="mb-3 text-sm font-semibold text-slate-200">Accuracy by Defect Type (%)</h3>
                <div className="h-56 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={defectChart}>
                      <CartesianGrid strokeDasharray="3 3" stroke="var(--chart-grid)" />
                      <XAxis dataKey="defect" tick={{ fill: '#94a3b8', fontSize: 10 }} angle={-20} textAnchor="end" interval={0} />
                      <YAxis domain={[0, 100]} tick={{ fill: '#94a3b8', fontSize: 11 }} />
                      <Tooltip />
                      <Bar dataKey="accuracyPct" fill="var(--chart-secondary)" radius={[3, 3, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>
          )}

          {/* Detailed Per-Task Table */}
          <div className="surface-panel overflow-hidden rounded-lg">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-line px-5 py-3">
              <div className="flex items-center gap-2 text-sm font-semibold text-slate-200">
                <FlaskConical className="h-4 w-4 text-cyan-400" />
                Evaluation Records
              </div>
              <div className="flex gap-2">
                {exportFiles.json && (
                  <a
                    href={api.exportBenchmarkUrl(exportFiles.json)}
                    download
                    className="rounded border border-line-strong bg-raised px-2.5 py-1 font-mono text-[11px] text-cyan-300 hover:border-cyan-500/40"
                  >
                    Download JSON
                  </a>
                )}
                {exportFiles.csv && (
                  <a
                    href={api.exportBenchmarkUrl(exportFiles.csv)}
                    download
                    className="rounded border border-line-strong bg-raised px-2.5 py-1 font-mono text-[11px] text-cyan-300 hover:border-cyan-500/40"
                  >
                    Download CSV
                  </a>
                )}
              </div>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="border-b border-line bg-sidebar font-mono text-[10px] uppercase text-slate-400">
                  <tr>
                    <th className="px-4 py-2.5">Task</th>
                    <th className="px-4 py-2.5">Mode</th>
                    <th className="px-4 py-2.5">Ground Truth</th>
                    <th className="px-4 py-2.5">Prediction / Status</th>
                    <th className="px-4 py-2.5">Det</th>
                    <th className="px-4 py-2.5">Cls</th>
                    <th className="px-4 py-2.5">Comp</th>
                    <th className="px-4 py-2.5">Loc IoU</th>
                    <th className="px-4 py-2.5">Latency</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-line">
                  {results.map((r) => {
                    const gtAns = taskMap[r.task_id]?.ground_truth.answer ?? r.defect_type;
                    return (
                      <tr key={r.task_id} className="hover:bg-panel-subtle">
                        <td className="px-4 py-2.5 font-mono text-slate-200">{r.task_id}</td>
                        <td className="px-4 py-2.5">
                          <StatusBadge tone={r.mode === 'live_nvidia' ? 'cyan' : 'amber'}>
                            {r.mode}
                          </StatusBadge>
                        </td>
                        <td className="px-4 py-2.5 text-slate-300">{gtAns}</td>
                        <td className="max-w-xs truncate px-4 py-2.5 text-slate-400">
                          {r.success
                            ? r.normalized_prediction?.short_answer || r.raw_response
                            : r.error_message || 'API Failure'}
                        </td>
                        <td className="px-4 py-2.5">{r.detection_correct === null || r.detection_correct === undefined ? '—' : r.detection_correct ? 'PASS' : 'FAIL'}</td>
                        <td className="px-4 py-2.5">{r.classification_correct === null || r.classification_correct === undefined ? '—' : r.classification_correct ? 'PASS' : 'FAIL'}</td>
                        <td className="px-4 py-2.5">{r.component_correct === null || r.component_correct === undefined ? '—' : r.component_correct ? 'PASS' : 'FAIL'}</td>
                        <td className="px-4 py-2.5 font-mono">{r.localization_iou !== null && r.localization_iou !== undefined ? r.localization_iou.toFixed(2) : '—'}</td>
                        <td className="px-4 py-2.5 font-mono">{r.latency_ms > 0 ? `${r.latency_ms.toFixed(0)} ms` : '—'}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
