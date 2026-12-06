import { useState } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'motion/react';
import { ArrowRight, Box, Cpu, FlaskConical, ScanEye, ShieldCheck, Wifi } from 'lucide-react';
import { api } from '../api/client';
import { AnimatedCounter } from '../components/ui/AnimatedCounter';
import { StatusBadge } from '../components/ui/StatusBadge';
import type { HealthResponse } from '../types/api';

interface OverviewPageProps {
  health: HealthResponse | null;
  onRefreshHealth: () => void;
}

export function OverviewPage({ health, onRefreshHealth }: OverviewPageProps) {
  const [verifying, setVerifying] = useState(false);
  const [verifyMsg, setVerifyMsg] = useState<string | null>(null);

  const handleVerifyNvidia = async () => {
    setVerifying(true);
    setVerifyMsg(null);
    try {
      const res = await api.verifyNvidia();
      setVerifyMsg(res.message);
      onRefreshHealth();
    } catch (err) {
      setVerifyMsg(err instanceof Error ? err.message : 'Verification failed');
    } finally {
      setVerifying(false);
    }
  };

  const latest = health?.latest_benchmark_summary;

  return (
    <div className="space-y-6">
      {/* Hero Command Panel */}
      <motion.section
        initial={{ opacity: 0, y: 8 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.25 }}
        className="surface-panel relative overflow-hidden rounded-xl p-6 sm:p-8"
      >
        <div className="pointer-events-none absolute inset-y-0 right-0 w-1/2 bg-[radial-gradient(circle_at_top_right,rgba(34,211,238,0.10),transparent_65%)]" />
        <div className="relative z-10 max-w-3xl">
          <div className="mb-3 flex flex-wrap items-center gap-2.5">
            <StatusBadge tone="cyan" dot>
              Challenge 02 · Visual Task Factory
            </StatusBadge>
            {health?.nvidia_ready ? (
              <StatusBadge tone="emerald" dot>
                NVIDIA VLM Configured
              </StatusBadge>
            ) : (
              <StatusBadge tone="amber" dot>
                Offline Validation Mode
              </StatusBadge>
            )}
          </div>

          <h1 className="text-3xl font-semibold tracking-tight text-slate-50 sm:text-4xl">
            AutoSight AI
          </h1>
          <p className="mt-1 font-mono text-xs tracking-[0.18em] text-cyan-400 uppercase">
            See the Fault. Verify the Intelligence.
          </p>
          <p className="mt-4 text-sm leading-relaxed text-slate-300">
            An automotive visual intelligence laboratory combining a{' '}
            <span className="font-medium text-slate-100">Synthetic Visual Task Factory</span>{' '}
            with independent metadata-derived ground truth and an{' '}
            <span className="font-medium text-slate-100">NVIDIA Vision-Language Inspection Assistant</span>.
          </p>

          <div className="mt-6 flex flex-wrap items-center gap-3">
            <Link
              to="/factory"
              className="inline-flex items-center gap-2 rounded-md bg-cyan-500 px-4 py-2 text-sm font-medium text-slate-950 transition-colors hover:bg-cyan-400"
            >
              <Cpu className="h-4 w-4" />
              Generate Challenges
              <ArrowRight className="h-4 w-4" />
            </Link>
            <Link
              to="/explorer"
              className="inline-flex items-center gap-2 rounded-md border border-line-strong bg-raised px-4 py-2 text-sm font-medium text-slate-200 transition-colors hover:border-cyan-500/40 hover:text-cyan-300"
            >
              <Box className="h-4 w-4" />
              Explore Engine 3D
            </Link>
            <button
              type="button"
              onClick={handleVerifyNvidia}
              disabled={verifying}
              className="inline-flex items-center gap-2 rounded-md border border-line-strong bg-panel px-3.5 py-2 text-xs font-mono text-slate-300 transition-colors hover:border-slate-500 disabled:opacity-50"
            >
              <Wifi className="h-3.5 w-3.5 text-cyan-400" />
              {verifying ? 'Checking Gateway...' : 'Verify NVIDIA Gateway'}
            </button>
          </div>

          {verifyMsg && (
            <div className="mt-3 rounded border border-line-strong bg-sidebar px-3 py-2 font-mono text-xs text-slate-300">
              {verifyMsg}
            </div>
          )}
        </div>
      </motion.section>

      {/* Real Backend Telemetry Strip */}
      <section className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <div className="surface-panel rounded-lg p-4">
          <div className="font-mono text-[11px] uppercase tracking-wider text-slate-400">
            Generated Tasks
          </div>
          <div className="mt-2 text-2xl font-semibold text-slate-100">
            <AnimatedCounter value={health?.total_tasks ?? 0} />
          </div>
          <div className="mt-1 text-xs text-slate-500">Persisted JSON challenges</div>
        </div>

        <div className="surface-panel rounded-lg p-4">
          <div className="font-mono text-[11px] uppercase tracking-wider text-slate-400">
            Schema Validated
          </div>
          <div className="mt-2 text-2xl font-semibold text-cyan-300">
            <AnimatedCounter value={health?.validated_tasks ?? 0} />
          </div>
          <div className="mt-1 text-xs text-slate-500">6-point deterministic checks</div>
        </div>

        <div className="surface-panel rounded-lg p-4">
          <div className="font-mono text-[11px] uppercase tracking-wider text-slate-400">
            Saved Benchmark Runs
          </div>
          <div className="mt-2 text-2xl font-semibold text-slate-100">
            <AnimatedCounter value={health?.saved_benchmark_runs ?? 0} />
          </div>
          <div className="mt-1 text-xs text-slate-500">JSON &amp; CSV archives</div>
        </div>

        <div className="surface-panel rounded-lg p-4">
          <div className="font-mono text-[11px] uppercase tracking-wider text-slate-400">
            Live VLM Accuracy
          </div>
          <div className="mt-2 text-2xl font-semibold text-slate-100">
            {latest && latest.overall_accuracy !== null ? (
              <AnimatedCounter value={latest.overall_accuracy * 100} decimals={1} suffix="%" />
            ) : (
              <span className="font-mono text-sm text-amber-300">Not Yet Run</span>
            )}
          </div>
          <div className="mt-1 text-xs text-slate-500">
            {latest && latest.evaluated_tasks > 0
              ? `${latest.evaluated_tasks} evaluated tasks`
              : 'Requires NVIDIA_API_KEY'}
          </div>
        </div>
      </section>

      {/* Two-Product Architecture Cards */}
      <section className="grid gap-4 md:grid-cols-3">
        <Link
          to="/factory"
          className="surface-panel group rounded-lg p-5 transition-colors hover:border-cyan-500/40"
        >
          <div className="flex items-center justify-between">
            <Cpu className="h-5 w-5 text-cyan-400" />
            <span className="font-mono text-[10px] uppercase text-slate-500">Product B</span>
          </div>
          <h2 className="mt-3 text-base font-semibold text-slate-100 group-hover:text-cyan-300">
            Synthetic Visual Task Factory
          </h2>
          <p className="mt-1.5 text-xs leading-relaxed text-slate-400">
            Synthesize engine-bay scenes, inject 9 controlled defect types, generate 7 question
            categories, and compute metadata-derived ground truth.
          </p>
        </Link>

        <Link
          to="/benchmark"
          className="surface-panel group rounded-lg p-5 transition-colors hover:border-cyan-500/40"
        >
          <div className="flex items-center justify-between">
            <FlaskConical className="h-5 w-5 text-cyan-400" />
            <span className="font-mono text-[10px] uppercase text-slate-500">Evaluation</span>
          </div>
          <h2 className="mt-3 text-base font-semibold text-slate-100 group-hover:text-cyan-300">
            Benchmark Laboratory
          </h2>
          <p className="mt-1.5 text-xs leading-relaxed text-slate-400">
            Evaluate NVIDIA Vision-Language Models with strict IoU localization, component
            accuracy, latency tracking, and honest API failure accounting.
          </p>
        </Link>

        <Link
          to="/inspect"
          className="surface-panel group rounded-lg p-5 transition-colors hover:border-cyan-500/40"
        >
          <div className="flex items-center justify-between">
            <ScanEye className="h-5 w-5 text-amber-400" />
            <span className="font-mono text-[10px] uppercase text-slate-500">Product A</span>
          </div>
          <h2 className="mt-3 text-base font-semibold text-slate-100 group-hover:text-cyan-300">
            Automotive Visual Inspection
          </h2>
          <p className="mt-1.5 text-xs leading-relaxed text-slate-400">
            Upload real engine photographs for preliminary visual observations, evidence
            extraction, and downloadable inspection reports.
          </p>
        </Link>
      </section>

      <div className="surface-panel flex items-center gap-3 rounded-lg px-4 py-3 text-xs text-slate-400">
        <ShieldCheck className="h-4 w-4 shrink-0 text-cyan-400" />
        <span>
          All synthetic ground truth is computed deterministically without AI inference. Live model
          metrics are never fabricated when NVIDIA credentials are absent.
        </span>
      </div>
    </div>
  );
}
