import { useEffect, useState, type ChangeEvent } from 'react';
import { AlertTriangle, Download, ScanEye, Upload } from 'lucide-react';
import { api } from '../api/client';
import { PageHeader } from '../components/ui/PageHeader';
import { StatusBadge } from '../components/ui/StatusBadge';
import type { InspectionApiResponse } from '../types/api';

const DISCLAIMER =
  'SuperVision provides preliminary visual observations, not a confirmed mechanical diagnosis. Internal engine faults cannot be reliably determined from an image alone. Consult a qualified automotive technician for physical inspection and diagnostic testing.';

export function InspectionPage() {
  const [file, setFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [notes, setNotes] = useState('');
  const [analyzing, setAnalyzing] = useState(false);
  const [result, setResult] = useState<InspectionApiResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleFileChange = (e: ChangeEvent<HTMLInputElement>) => {
    const chosen = e.target.files?.[0] || null;
    if (previewUrl) {
      URL.revokeObjectURL(previewUrl);
    }
    setResult(null);
    setError(null);
    if (!chosen) {
      setFile(null);
      setPreviewUrl(null);
      return;
    }
    if (!['image/png', 'image/jpeg', 'image/webp'].includes(chosen.type)) {
      setFile(null);
      setPreviewUrl(null);
      setError('Unsupported file type. Please upload a PNG, JPG, or WEBP image.');
      return;
    }
    if (chosen.size > 10 * 1024 * 1024) {
      setFile(null);
      setPreviewUrl(null);
      setError('Image exceeds the 10 MB upload limit.');
      return;
    }
    setFile(chosen);
    setPreviewUrl(URL.createObjectURL(chosen));
  };

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  const handleAnalyze = async () => {
    if (!file) return;
    setAnalyzing(true);
    setError(null);
    try {
      const res = await api.inspectImage(file, notes);
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Inspection request failed');
    } finally {
      setAnalyzing(false);
    }
  };

  const handleDownloadReport = () => {
    if (!result) return;
    const blob = new Blob([result.markdown_report], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `inspection_report_${result.image_name.replace(/\.[^.]+$/, '')}.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Product A · Real-Image Assessment"
        title="Automotive Visual Inspection"
        subtitle="Upload an engine-bay photograph for preliminary NVIDIA Vision-Language assessment"
      />

      <div className="flex items-start gap-3 rounded-lg border border-amber-500/30 bg-amber-500/10 px-4 py-3 text-xs text-amber-200">
        <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-400" />
        <span>{DISCLAIMER}</span>
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        {/* Upload & Preview */}
        <section className="surface-panel space-y-4 rounded-lg p-5 lg:col-span-5">
          <div>
            <label className="block font-mono text-[11px] uppercase text-slate-400">
              Engine Bay Image (PNG / JPG / WEBP)
            </label>
            <label className="mt-2 flex cursor-pointer flex-col items-center justify-center rounded-lg border border-dashed border-line-strong bg-sidebar px-4 py-6 text-center hover:border-cyan-500/40">
              <Upload className="mb-2 h-5 w-5 text-cyan-400" />
              <span className="text-xs font-medium text-slate-200">
                {file ? file.name : 'Click to select an engine photograph'}
              </span>
              <span className="mt-1 text-[11px] text-slate-500">
                Processed server-side; NVIDIA credentials remain on backend
              </span>
              <input
                type="file"
                accept="image/png,image/jpeg,image/webp"
                onChange={handleFileChange}
                className="hidden"
              />
            </label>
          </div>

          {previewUrl && (
            <div className="overflow-hidden rounded border border-line-strong bg-app">
              <img src={previewUrl} alt="Engine preview" className="max-h-64 w-full object-contain" />
            </div>
          )}

          <div>
            <label className="block font-mono text-[11px] uppercase text-slate-400">
              Optional Technician Notes
            </label>
            <input
              type="text"
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              placeholder="e.g., Check battery terminals and coolant hose"
              className="mt-1.5 w-full rounded border border-line-strong bg-sidebar px-3 py-2 text-xs text-slate-100 placeholder-slate-500"
            />
          </div>

          <button
            type="button"
            onClick={handleAnalyze}
            disabled={!file || analyzing}
            className="inline-flex w-full items-center justify-center gap-2 rounded-md bg-cyan-500 px-4 py-2 text-sm font-medium text-slate-950 hover:bg-cyan-400 disabled:opacity-50"
          >
            <ScanEye className="h-4 w-4" />
            {analyzing ? 'Analyzing with NVIDIA VLM...' : 'Run Visual Inspection'}
          </button>

          {error && (
            <div className="rounded border border-rose-500/30 bg-rose-500/10 px-3 py-2 text-xs text-rose-300">
              {error}
            </div>
          )}
        </section>

        {/* Results */}
        <section className="surface-panel rounded-lg p-5 lg:col-span-7">
          {!result ? (
            <div className="flex h-full min-h-[280px] flex-col items-center justify-center text-center text-xs text-slate-500">
              <ScanEye className="mb-2 h-7 w-7 text-slate-600" />
              Upload an engine image and click Run Visual Inspection to view structured findings.
            </div>
          ) : !result.observation.success ? (
            <div className="space-y-3">
              <StatusBadge tone="amber" dot>
                Inspection Unavailable
              </StatusBadge>
              <p className="text-sm text-amber-200">{result.observation.error_message}</p>
              <p className="text-xs text-slate-400">
                Configure <code className="text-cyan-300">NVIDIA_API_KEY</code> on the FastAPI
                backend to enable live multimodal inspection.
              </p>
            </div>
          ) : (
            <div className="space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <StatusBadge tone="emerald" dot>
                    Analysis Complete
                  </StatusBadge>
                  <span className="font-mono text-xs text-slate-400">
                    {result.observation.model_name} · {result.observation.latency_ms.toFixed(0)} ms
                  </span>
                </div>
                <button
                  type="button"
                  onClick={handleDownloadReport}
                  className="inline-flex items-center gap-1.5 rounded border border-line-strong bg-raised px-3 py-1.5 text-xs text-cyan-300 hover:border-cyan-500/40"
                >
                  <Download className="h-3.5 w-3.5" />
                  Download Report (.md)
                </button>
              </div>

              <div className="grid gap-3 sm:grid-cols-2">
                <div className="rounded border border-line bg-sidebar p-3">
                  <div className="font-mono text-[10px] uppercase text-slate-400">
                    Observed Components
                  </div>
                  <ul className="mt-1.5 space-y-1 text-xs text-slate-200">
                    {result.observation.observed_components.map((c, idx) => (
                      <li key={idx}>• {c}</li>
                    ))}
                  </ul>
                </div>

                <div className="rounded border border-line bg-sidebar p-3">
                  <div className="font-mono text-[10px] uppercase text-amber-400">
                    Suspected Abnormalities
                  </div>
                  <ul className="mt-1.5 space-y-1 text-xs text-slate-200">
                    {result.observation.suspected_abnormalities.map((a, idx) => (
                      <li key={idx}>• {a}</li>
                    ))}
                  </ul>
                </div>
              </div>

              <div className="rounded border border-line bg-sidebar p-3 text-xs">
                <div className="font-mono text-[10px] uppercase text-slate-400">
                  Visual Evidence &amp; Approximate Location
                </div>
                <p className="mt-1 text-slate-200">
                  <span className="text-cyan-300">Location:</span>{' '}
                  {result.observation.approximate_location}
                </p>
                <p className="mt-1 text-slate-300">{result.observation.visual_evidence}</p>
              </div>

              <div className="rounded border border-line bg-sidebar p-3 text-xs">
                <div className="font-mono text-[10px] uppercase text-slate-400">
                  Recommended Follow-Up
                </div>
                <ul className="mt-1.5 space-y-1 text-slate-300">
                  {result.observation.recommended_followup.map((step, idx) => (
                    <li key={idx}>• {step}</li>
                  ))}
                </ul>
              </div>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
