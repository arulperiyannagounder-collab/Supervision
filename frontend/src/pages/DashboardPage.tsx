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
import { AlertCircle, RefreshCw } from 'lucide-react';
import { api } from '../api/client';
import { AnimatedCounter } from '../components/ui/AnimatedCounter';
import { PageHeader } from '../components/ui/PageHeader';
import { StatusBadge } from '../components/ui/StatusBadge';
import type { BenchmarkRunEntry, VisualTask } from '../types/api';

export function DashboardPage() {
  const [tasks, setTasks] = useState<VisualTask[]>([]);
  const [latestRun, setLatestRun] = useState<BenchmarkRunEntry | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadData = async () => {
    setLoading(true);
    setError(null);
    try {
      const [taskRes, benchRes] = await Promise.all([
        api.listTasks(),
        api.listBenchmarkResults(),
      ]);
      setTasks(taskRes.tasks);
      setLatestRun(benchRes.latest);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load dashboard data');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadData();
  }, []);

  const normalCount = tasks.filter((t) => !t.defect_present).length;
  const defectiveCount = tasks.length - normalCount;
  const validatedCount = tasks.filter((t) => t.validation_status === 'passed').length;

  const summary = latestRun?.summary;
  const hasLiveEval = Boolean(summary && summary.evaluated_tasks > 0);

  const defectChartData = Object.entries(
    tasks.reduce<Record<string, number>>((acc, t) => {
      acc[t.defect_type] = (acc[t.defect_type] || 0) + 1;
      return acc;
    }, {}),
  ).map(([name, count]) => ({
    name: name.replace(/_/g, ' '),
    count,
  }));

  const difficultyChartData = ['easy', 'medium', 'hard'].map((diff) => ({
    difficulty: diff,
    count: tasks.filter((t) => t.difficulty === diff).length,
  }));

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Telemetry & Dataset State"
        title="Command Dashboard"
        subtitle="Live inventory of synthetic visual tasks, validation status, and NVIDIA benchmark metrics"
        actions={
          <button
            type="button"
            onClick={loadData}
            disabled={loading}
            className="inline-flex items-center gap-2 rounded-md border border-line-strong bg-panel-subtle px-3 py-1.5 text-xs font-medium text-slate-200 hover:border-cyan-500/40"
          >
            <RefreshCw className={`h-3.5 w-3.5 ${loading ? 'animate-spin' : ''}`} />
            Refresh
          </button>
        }
      />

      {error && (
        <div className="flex items-center gap-2 rounded-lg border border-rose-500/30 bg-rose-500/10 px-4 py-3 text-sm text-rose-300">
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Dataset KPIs */}
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-5">
        <div className="surface-panel rounded-lg p-4">
          <div className="font-mono text-[11px] uppercase text-slate-400">Total Tasks</div>
          <div className="mt-1.5 text-2xl font-semibold text-slate-100">
            <AnimatedCounter value={tasks.length} />
          </div>
        </div>
        <div className="surface-panel rounded-lg p-4">
          <div className="font-mono text-[11px] uppercase text-slate-400">Normal Samples</div>
          <div className="mt-1.5 text-2xl font-semibold text-emerald-300">
            <AnimatedCounter value={normalCount} />
          </div>
        </div>
        <div className="surface-panel rounded-lg p-4">
          <div className="font-mono text-[11px] uppercase text-slate-400">Defective Samples</div>
          <div className="mt-1.5 text-2xl font-semibold text-amber-300">
            <AnimatedCounter value={defectiveCount} />
          </div>
        </div>
        <div className="surface-panel rounded-lg p-4">
          <div className="font-mono text-[11px] uppercase text-slate-400">Validated Tasks</div>
          <div className="mt-1.5 text-2xl font-semibold text-cyan-300">
            <AnimatedCounter value={validatedCount} />
          </div>
        </div>
        <div className="surface-panel rounded-lg p-4">
          <div className="font-mono text-[11px] uppercase text-slate-400">Evaluated (Live)</div>
          <div className="mt-1.5 text-2xl font-semibold text-slate-100">
            <AnimatedCounter value={summary?.evaluated_tasks ?? 0} />
          </div>
        </div>
      </div>

      {/* Model Performance Section */}
      <section className="surface-panel rounded-lg p-5">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-base font-semibold text-slate-100">
              NVIDIA Vision Model Benchmark Performance
            </h2>
            <p className="text-xs text-slate-400">
              Latest run: {latestRun ? latestRun.filename : 'None'}
            </p>
          </div>
          {hasLiveEval ? (
            <StatusBadge tone="emerald" dot>
              Live Evaluation Data
            </StatusBadge>
          ) : (
            <StatusBadge tone="amber" dot>
              Live model evaluation not yet available.
            </StatusBadge>
          )}
        </div>

        {!hasLiveEval ? (
          <div className="rounded-md border border-line bg-sidebar px-4 py-6 text-center text-sm text-slate-400">
            Live model evaluation not yet available. Configure <code className="text-cyan-300">NVIDIA_API_KEY</code> on
            the backend and run a live evaluation in Benchmark Lab to populate accuracy metrics.
          </div>
        ) : (
          <div className="grid grid-cols-2 gap-4 sm:grid-cols-5">
            <div className="surface-elevated rounded-md p-3.5">
              <div className="font-mono text-[10px] uppercase text-slate-400">Detection Acc</div>
              <div className="mt-1 text-xl font-semibold text-cyan-300">
                {summary?.detection_accuracy !== null && summary?.detection_accuracy !== undefined
                  ? `${(summary.detection_accuracy * 100).toFixed(1)}%`
                  : 'N/A'}
              </div>
            </div>
            <div className="surface-elevated rounded-md p-3.5">
              <div className="font-mono text-[10px] uppercase text-slate-400">Classification Acc</div>
              <div className="mt-1 text-xl font-semibold text-slate-100">
                {summary?.classification_accuracy !== null && summary?.classification_accuracy !== undefined
                  ? `${(summary.classification_accuracy * 100).toFixed(1)}%`
                  : 'N/A'}
              </div>
            </div>
            <div className="surface-elevated rounded-md p-3.5">
              <div className="font-mono text-[10px] uppercase text-slate-400">Component Acc</div>
              <div className="mt-1 text-xl font-semibold text-slate-100">
                {summary?.component_accuracy !== null && summary?.component_accuracy !== undefined
                  ? `${(summary.component_accuracy * 100).toFixed(1)}%`
                  : 'N/A'}
              </div>
            </div>
            <div className="surface-elevated rounded-md p-3.5">
              <div className="font-mono text-[10px] uppercase text-slate-400">Mean Loc IoU</div>
              <div className="mt-1 text-xl font-semibold text-slate-100">
                {summary?.mean_localization_iou !== null && summary?.mean_localization_iou !== undefined
                  ? summary.mean_localization_iou.toFixed(3)
                  : 'N/A'}
              </div>
            </div>
            <div className="surface-elevated rounded-md p-3.5">
              <div className="font-mono text-[10px] uppercase text-slate-400">API Failures</div>
              <div className="mt-1 text-xl font-semibold text-amber-300">
                {summary?.api_failures ?? 0}
              </div>
            </div>
          </div>
        )}
      </section>

      {/* Charts */}
      <div className="grid gap-4 lg:grid-cols-2">
        <div className="surface-panel rounded-lg p-5">
          <h3 className="mb-4 text-sm font-semibold text-slate-200">Defect Type Distribution</h3>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={defectChartData} margin={{ top: 8, right: 12, left: -16, bottom: 24 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--chart-grid)" />
                <XAxis
                  dataKey="name"
                  tick={{ fill: 'var(--chart-text)', fontSize: 10 }}
                  angle={-25}
                  textAnchor="end"
                  interval={0}
                />
                <YAxis tick={{ fill: 'var(--chart-text)', fontSize: 11 }} allowDecimals={false} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: 'var(--chart-tooltip)',
                    borderColor: 'var(--chart-border)',
                    color: 'var(--app-text)',
                    fontSize: '12px',
                  }}
                />
                <Bar dataKey="count" fill="var(--chart-primary)" radius={[3, 3, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="surface-panel rounded-lg p-5">
          <h3 className="mb-4 text-sm font-semibold text-slate-200">Difficulty Distribution</h3>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={difficultyChartData} margin={{ top: 8, right: 12, left: -16, bottom: 8 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--chart-grid)" />
                <XAxis dataKey="difficulty" tick={{ fill: 'var(--chart-text)', fontSize: 12 }} />
                <YAxis tick={{ fill: 'var(--chart-text)', fontSize: 11 }} allowDecimals={false} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: 'var(--chart-tooltip)',
                    borderColor: 'var(--chart-border)',
                    color: 'var(--app-text)',
                    fontSize: '12px',
                  }}
                />
                <Bar dataKey="count" fill="var(--chart-secondary)" radius={[3, 3, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
}
