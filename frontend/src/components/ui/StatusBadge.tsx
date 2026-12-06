import type { ReactNode } from 'react';

type Tone = 'cyan' | 'amber' | 'emerald' | 'rose' | 'slate';

const TONE_CLASSES: Record<Tone, string> = {
  cyan: 'border-cyan-500/30 bg-cyan-500/10 text-cyan-300',
  amber: 'border-amber-500/30 bg-amber-500/10 text-amber-300',
  emerald: 'border-emerald-500/30 bg-emerald-500/10 text-emerald-300',
  rose: 'border-rose-500/30 bg-rose-500/10 text-rose-300',
  slate: 'border-slate-700 bg-slate-800/60 text-slate-300',
};

export function StatusBadge({
  tone = 'slate',
  children,
  dot = false,
}: {
  tone?: Tone;
  children: ReactNode;
  dot?: boolean;
}) {
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded border px-2 py-0.5 font-mono text-[11px] font-medium tracking-wide uppercase ${TONE_CLASSES[tone]}`}
    >
      {dot && (
        <span
          className={`h-1.5 w-1.5 rounded-full ${
            tone === 'cyan'
              ? 'bg-cyan-400'
              : tone === 'amber'
                ? 'bg-amber-400'
                : tone === 'emerald'
                  ? 'bg-emerald-400'
                  : tone === 'rose'
                    ? 'bg-rose-400'
                    : 'bg-slate-400'
          }`}
        />
      )}
      {children}
    </span>
  );
}
