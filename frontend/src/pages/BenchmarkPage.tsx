import { useEffect, useState } from 'react';
import {
  AlertTriangle,
  Download,
  FlaskConical,
  Loader2,
  Play,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { api } from '../api/client';
import { AnimatedCounter } from '../components/ui/AnimatedCounter';
import { StatusBadge } from '../components/ui/StatusBadge';
import type { BenchmarkRunEntry, EvaluationResult, HealthResponse } from '../types/api';

export function BenchmarkPage({
  health,
  onBenchmarkDone,
}: {
  health: HealthResponse | null;
  onBenchmarkDone: () => void;
}) {
  const [latestRun, setLatestRun] = useState<BenchmarkRunEntry | null>(null);
  const [runs, setRuns] = useState<BenchmarkRunEntry[]>([]);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadResults = async () => {
    try {
      const res = await api.listBenchmarkResults();
      setRuns(res.runs);
      setLatestRun(res.latest);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load benchmark results');
    }
  };

  useEffect(() => {
    loadResults();
  }, []);

  const handleRun = async () => {
    setRunning(true);
    setError(null);
    try {
      const res = await api.runBenchmark({});
      setLatestRun({
        filename: res.json_file,
        csv_filename: res.csv_file,
        generated_at: new Date().toISOString(),
        summary: res.summary,
        results: res.results,
      });
      await loadResults();
      onBenchmarkDone();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Benchmark run failed');
    } finally {
      setRunning(false);
    }
  };

  const summary = latestRun?.summary;
  const results: EvaluationResult[] = latestRun?.results || [];

  const diffChartData = summary
    ? Object.entries(summary.by_difficulty).map(([name, val]) => ({
        name,
        accuracy: Math.round(val.accuracy * 100),
        count: val.count,
      }))
    : [];

  const defectChartData = summary
    ? Object.entries(summary.by_defect_type).map(([name, val]) => ({
        name,
        accuracy: Math.round(val.accuracy * 100),
        count: val.count,
      }))
    : [];

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-slate-50">
            Benchmark Laboratory
          </h1>
          <p className="text-sm text-slate-400">
            Compare model predictions against independent ground truth with strict IoU
            localization and error analysis.
          </p>
        </div>

        <div className="flex items-center gap-2">
          {latestRun && (
            <>
              <a
                href={api.exportBenchmarkUrl(latestRun.filename)}
                download={latestRun.filename}
                className="inline-flex items-center gap-1.5 rounded border border-line-strong bg-panel-subtle px-3 py-2 text-xs text-slate-200 hover:border-cyan-500/40"
              >
                <Download className="h-3.5 w-3.5" />
                JSON
              </a>
              {latestRun.csv_filename && (
                <a
                  href={api.exportBenchmarkUrl(latestRun.csv_filename)}
                  download={latestRun.csv_filename}
                  className="inline-flex items-center gap-1.5 rounded border border-line-strong bg-panel-subtle px-3 py-2 text-xs text-slate-200 hover:border-cyan-500/40"
                >
                  <Download className="h-3.5 w-3.5" />
                  CSV
                </a>
              )}
            </>
          )}
          <button
            type="button"
            onClick={handleRun}
            disabled={running}
            className="inline-flex items-center gap-2 rounded-md bg-cyan-500 px-4 py-2 text-xs font-semibold text-slate-950 hover:bg-cyan-400 disabled:opacity-50"
          >
            {running ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Play className="h-3.5 w-3.5" />}
            {running
              ? 'Evaluating...'
              : health?.nvidia_ready
                ? 'Run Live NVIDIA Benchmark'
                : 'Run Offline Validation'}
          </button>
        </div>
      </div>

      {!health?.nvidia_ready && (
        <div className="flex items-start gap-2.5 rounded-lg border border-amber-500/30 bg-amber-500/10 p-3.5 text-xs text-amber-200">
          <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-400" />
          <span>
            NVIDIA API credentials are not configured on the backend. Running benchmark executes
            deterministic <span className="font-mono">offline_validation</span> without fabricating
            VLM accuracy scores.
          </span>
        </div>
      )}

      {error && (
        <div className="rounded-md border border-rose-500/40 bg-rose-500/10 p-3 text-xs text-rose-200">
          {error}
        </div>
      )}

      {summary ? (
        <>
          {/* Summary Metrics */}
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
            <div className="surface-panel rounded-lg p-4">
              <div className="font-mono text-[11px] uppercase text-slate-400">Total Tasks</div>
              <div className="mt-1.5 text-2xl font-semibold text-slate-50">
                <AnimatedCounter value={summary.total_tasks} />
              </div>
            </div>
            <div className="surface-panel rounded-lg p-4">
              <div className="font-mono text-[11px] uppercase text-slate-400">Evaluated</div>
              <div className="mt-1.5 text-2xl font-semibold text-cyan-300">
                <AnimatedCounter value={summary.evaluated_tasks} />
              </div>
            </div>
            <div className="surface-panel rounded-lg p-4">
              <div className="font-mono text-[11px] uppercase text-slate-400">Overall Accuracy</div>
              <div className="mt-1.5 text-2xl font-semibold text-emerald-400">
                {summary.overall_accuracy != null ? (
                  <AnimatedCounter value={summary.overall_accuracy * 100} decimals={1} suffix="%" />
                ) : (
                  <span className="text-slate-500 font-mono text-lg">N/A</span>
                )}
              </div>
            </div>
            <div className="surface-panel rounded-lg p-4">
              <div className="font-mono text-[11px] uppercase text-slate-400">Mean IoU</div>
              <div className="mt-1.5 text-2xl font-semibold text-slate-100">
                {summary.mean_localization_iou != null ? (
                  <AnimatedCounter value={summary.mean_localization_iou} decimals={3} />
                ) : (
                  <span className="text-slate-500 font-mono text-lg">N/A</span>
                )}
              </div>
            </div>
            <div className="surface-panel rounded-lg p-4">
              <div className="font-mono text-[11px] uppercase text-slate-400">API / Offline</div>
              <div className="mt-1.5 text-2xl font-semibold text-amber-300">
                <AnimatedCounter value={summary.api_failures} />
              </div>
            </div>
          </div>

          {/* Charts (when live data exists) */}
          {(diffChartData.length > 0 || defectChartData.length > 0) && (
            <div className="grid gap-6 lg:grid-cols-2">
              <div className="surface-panel rounded-lg p-5">
                <h2 className="mb-4 text-sm font-semibold text-slate-100">
                  Accuracy by Difficulty (%)
                </h2>
                <div className="h-56">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={diffChartData}>
                      <CartesianGrid strokeDasharray="3 3" stroke="var(--chart-grid)" />
                      <XAxis dataKey="name" stroke="var(--chart-text)" fontSize={12} />
                      <YAxis domain={[0, 100]} stroke="var(--chart-text)" fontSize={12} />
                      <Tooltip
                        contentStyle={{
                          backgroundColor: 'var(--chart-tooltip)',
                          borderColor: 'var(--chart-border)',
                          fontSize: '12px',
                        }}
                      />
                      <Bar dataKey="accuracy" fill="var(--chart-primary)" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              <div className="surface-panel rounded-lg p-5">
                <h2 className="mb-4 text-sm font-semibold text-slate-100">
                  Accuracy by Defect Type (%)
                </h2>
                <div className="h-56">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={defectChartData}>
                      <CartesianGrid strokeDasharray="3 3" stroke="var(--chart-grid)" />
                      <XAxis dataKey="name" stroke="var(--chart-text)" fontSize={10} />
                      <YAxis domain={[0, 100]} stroke="var(--chart-text)" fontSize={12} />
                      <Tooltip
                        contentStyle={{
                          backgroundColor: 'var(--chart-tooltip)',
                          borderColor: 'var(--chart-border)',
                          fontSize: '12px',
                        }}
                      />
                      <Bar dataKey="accuracy" fill="var(--chart-secondary)" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>
          )}

          {/* Detailed Results & Error Analysis Table */}
          <div className="surface-panel rounded-lg p-5">
            <div className="mb-4 flex items-center justify-between">
              <h2 className="text-sm font-semibold text-slate-100">
                Evaluation Records & Error Analysis ({results.length})
              </h2>
              <span className="font-mono text-xs text-slate-500">
                Saved runs: {runs.length}
              </span>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-line font-mono text-[11px] uppercase text-slate-500">
                    <th className="pb-2 pr-3">Task ID</th>
                    <th className="pb-2 pr-3">Mode</th>
                    <th className="pb-2 pr-3">Defect</th>
                    <th className="pb-2 pr-3">Category</th>
                    <th className="pb-2 pr-3">IoU</th>
                    <th className="pb-2 pr-3">Outcome</th>
                    <th className="pb-2">Details / Error</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#1a202c]">
                  {results.map((r) => (
                    <tr key={r.task_id} className="hover:bg-slate-800/30">
                      <td className="py-2 pr-3 font-mono text-cyan-300">{r.task_id}</td>
                      <td className="py-2 pr-3 font-mono text-slate-400">{r.mode}</td>
                      <td className="py-2 pr-3 text-slate-200">{r.defect_type}</td>
                      <td className="py-2 pr-3 text-slate-400">{r.question_category}</td>
                      <td className="py-2 pr-3 font-mono text-slate-300">
                        {r.localization_iou != null ? r.localization_iou.toFixed(3) : '—'}
                      </td>
                      <td className="py-2 pr-3">
                        <StatusBadge
                          tone={
                            !r.success ? 'amber' : r.overall_correct ? 'emerald' : 'rose'
                          }
                        >
                          {!r.success ? 'unrun/fail' : r.overall_correct ? 'correct' : 'incorrect'}
                        </StatusBadge>
                      </td>
                      <td className="py-2 text-slate-400 max-w-xs truncate">
                        {r.error_message || r.normalized_prediction?.short_answer || '—'}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      ) : (
        <div className="surface-panel flex flex-col items-center justify-center rounded-lg p-12 text-center">
          <FlaskConical className="h-8 w-8 text-slate-600" />
          <p className="mt-3 text-sm text-slate-300">No benchmark runs recorded yet.</p>
          <p className="mt-1 text-xs text-slate-500">
            Click the button above to run evaluation against the current Visual Task Factory
            dataset.
          </p>
        </div>
      )}
    </div>
  );
}
