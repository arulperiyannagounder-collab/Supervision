import { useEffect, useState } from 'react';
import { Download, FileBarChart2, ShieldCheck } from 'lucide-react';
import { api } from '../api/client';
import { StatusBadge } from '../components/ui/StatusBadge';
import type { BenchmarkRunEntry, HealthResponse } from '../types/api';

export function ReportsPage({ health }: { health: HealthResponse | null }) {
  const [runs, setRuns] = useState<BenchmarkRunEntry[]>([]);

  useEffect(() => {
    api
      .listBenchmarkResults()
      .then((res) => setRuns(res.runs))
      .catch(() => {});
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-slate-50">
          Reports & Documentation
        </h1>
        <p className="text-sm text-slate-400">
          Dataset validation summary, independent ground-truth methodology, and exportable
          benchmark artifacts.
        </p>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="surface-panel rounded-lg p-5 space-y-3">
          <div className="flex items-center gap-2">
            <ShieldCheck className="h-4 w-4 text-cyan-400" />
            <h2 className="text-sm font-semibold text-slate-100">
              Dataset & Validation Summary
            </h2>
          </div>
          <div className="grid grid-cols-2 gap-3 font-mono text-xs">
            <div className="rounded border border-line bg-header p-3">
              <div className="text-slate-500">Total Tasks</div>
              <div className="mt-1 text-lg text-slate-100">{health?.total_tasks ?? 0}</div>
            </div>
            <div className="rounded border border-line bg-header p-3">
              <div className="text-slate-500">Validated Passed</div>
              <div className="mt-1 text-lg text-emerald-400">{health?.validated_tasks ?? 0}</div>
            </div>
          </div>
          <p className="text-xs text-slate-400 leading-relaxed">
            Every generated task undergoes deterministic validation in{' '}
            <span className="font-mono text-slate-300">engine/task_validator.py</span>: image
            existence, exact dimension matching, bounding-box bounds verification, and normal vs.
            defective metadata consistency.
          </p>
        </div>

        <div className="surface-panel rounded-lg p-5 space-y-3">
          <h2 className="text-sm font-semibold text-slate-100">
            Evaluation Methodology & Limitations
          </h2>
          <ul className="list-disc pl-4 text-xs text-slate-300 space-y-1.5 leading-relaxed">
            <li>
              <strong className="text-slate-100">Independent Ground Truth:</strong> Derived solely
              from deterministic scene and defect injection metadata.
            </li>
            <li>
              <strong className="text-slate-100">Strict Localization:</strong> Awards IoU
              localization credit only when a numeric bounding box is returned (threshold 0.25);
              vague text-only regions score 0.0.
            </li>
            <li>
              <strong className="text-slate-100">Model Limitations:</strong> Real-world inspection
              is restricted to visible surface cues and never diagnoses internal mechanical faults.
            </li>
          </ul>
        </div>
      </div>

      {/* Exportable Benchmark Artifacts */}
      <div className="surface-panel rounded-lg p-5 space-y-4">
        <div className="flex items-center gap-2">
          <FileBarChart2 className="h-4 w-4 text-cyan-400" />
          <h2 className="text-sm font-semibold text-slate-100">
            Saved Benchmark Reports ({runs.length})
          </h2>
        </div>

        {runs.length === 0 ? (
          <div className="rounded border border-dashed border-line-strong p-6 text-center text-xs text-slate-400">
            No benchmark reports exported yet. Run an evaluation in the Benchmark Laboratory.
          </div>
        ) : (
          <div className="space-y-2">
            {runs.map((run) => (
              <div
                key={run.filename}
                className="flex flex-wrap items-center justify-between gap-3 rounded border border-line bg-header p-3 text-xs"
              >
                <div className="space-y-1">
                  <div className="font-mono text-slate-200">{run.filename}</div>
                  <div className="flex items-center gap-2 text-[11px] text-slate-500">
                    <span>Tasks: {run.summary.total_tasks}</span>
                    <span>Evaluated: {run.summary.evaluated_tasks}</span>
                    <StatusBadge tone={run.summary.evaluated_tasks > 0 ? 'cyan' : 'amber'}>
                      {run.summary.evaluated_tasks > 0 ? 'Live VLM' : 'Offline Validation'}
                    </StatusBadge>
                  </div>
                </div>

                <div className="flex items-center gap-2">
                  <a
                    href={api.exportBenchmarkUrl(run.filename)}
                    download={run.filename}
                    className="inline-flex items-center gap-1 rounded border border-line-strong px-2.5 py-1 text-xs text-slate-300 hover:border-cyan-500/40"
                  >
                    <Download className="h-3 w-3" />
                    JSON
                  </a>
                  {run.csv_filename && (
                    <a
                      href={api.exportBenchmarkUrl(run.csv_filename)}
                      download={run.csv_filename}
                      className="inline-flex items-center gap-1 rounded border border-line-strong px-2.5 py-1 text-xs text-slate-300 hover:border-cyan-500/40"
                    >
                      <Download className="h-3 w-3" />
                      CSV
                    </a>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
