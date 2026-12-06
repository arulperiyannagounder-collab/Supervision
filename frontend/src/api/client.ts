import type {
  BenchmarkRunEntry,
  BenchmarkSummary,
  CounterfactualPair,
  DefectType,
  DifficultyLevel,
  EvaluationMode,
  EvaluationResult,
  HealthResponse,
  InspectionApiResponse,
  QuestionCategory,
  VisualTask,
  VisualValidationResult,
} from '../types/api';

const API_BASE = import.meta.env.VITE_API_BASE || '';

async function requestJson<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${url}`, init);
  if (!res.ok) {
    let detail = `HTTP ${res.status}`;
    try {
      const err = await res.json();
      detail = err.detail || JSON.stringify(err);
    } catch {
      detail = await res.text();
    }
    throw new Error(detail || `Request failed (${res.status})`);
  }
  return res.json() as Promise<T>;
}

export function mediaImageUrl(relPath: string): string {
  const clean = relPath.replace(/^generated_images\//, '');
  return `${API_BASE}/media/images/${clean}`;
}

export const api = {
  getHealth: () => requestJson<HealthResponse>('/api/health'),

  verifyNvidia: () =>
    requestJson<{ connected: boolean; message: string; model: string }>(
      '/api/health/verify-nvidia',
      { method: 'POST' },
    ),

  listTasks: (params?: {
    defect_type?: DefectType;
    difficulty?: DifficultyLevel;
    defect_present?: boolean;
  }) => {
    const qs = new URLSearchParams();
    if (params?.defect_type) qs.set('defect_type', params.defect_type);
    if (params?.difficulty) qs.set('difficulty', params.difficulty);
    if (params?.defect_present !== undefined)
      qs.set('defect_present', String(params.defect_present));
    const q = qs.toString();
    return requestJson<{ count: number; tasks: VisualTask[] }>(
      `/api/tasks${q ? `?${q}` : ''}`,
    );
  },

  getTask: (taskId: string) => requestJson<VisualTask>(`/api/tasks/${taskId}`),

  generateTasks: (payload: {
    count: number;
    defect_types?: DefectType[] | null;
    difficulties?: DifficultyLevel[] | null;
    normal_ratio: number;
    base_seed: number;
    question_category?: QuestionCategory | null;
  }) =>
    requestJson<{ generated_count: number; tasks: VisualTask[] }>(
      '/api/tasks/generate',
      {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      },
    ),

  validateTask: (taskId: string) =>
    requestJson<{
      task_id: string;
      valid: boolean;
      errors: string[];
      validation_status: string;
    }>(`/api/tasks/${taskId}/validate`, { method: 'POST' }),

  validateAllTasks: () =>
    requestJson<{
      total: number;
      passed: number;
      failed: number;
      failures: Array<{ task_id: string; errors: string[] }>;
    }>('/api/tasks/validate-all', { method: 'POST' }),

  exportTaskUrl: (taskId: string) => `${API_BASE}/api/tasks/${taskId}/export`,

  listPairs: () =>
    requestJson<{ count: number; pairs: CounterfactualPair[] }>('/api/pairs'),

  generatePairs: (payload: {
    pair_count: number;
    defect_types?: DefectType[] | null;
    difficulties?: DifficultyLevel[] | null;
    base_seed: number;
    question_category?: QuestionCategory | null;
  }) =>
    requestJson<{
      generated_pairs: number;
      pairs: CounterfactualPair[];
      validations: VisualValidationResult[];
    }>('/api/pairs/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),

  validatePair: (pairId: string) =>
    requestJson<VisualValidationResult>(`/api/pairs/${pairId}/validate`, {
      method: 'POST',
    }),

  inspectImage: async (file: File, userNotes: string): Promise<InspectionApiResponse> => {
    const form = new FormData();
    form.append('file', file);
    form.append('user_notes', userNotes);
    return requestJson<InspectionApiResponse>('/api/inspect', {
      method: 'POST',
      body: form,
    });
  },

  runBenchmark: (payload: { task_ids?: string[] | null; mode?: EvaluationMode | null }) =>
    requestJson<{
      summary: BenchmarkSummary;
      results: EvaluationResult[];
      json_file: string;
      csv_file: string;
    }>('/api/benchmark/run', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),

  listBenchmarkResults: () =>
    requestJson<{ runs: BenchmarkRunEntry[]; latest: BenchmarkRunEntry | null }>(
      '/api/benchmark/results',
    ),

  exportBenchmarkUrl: (filename: string) =>
    `${API_BASE}/api/benchmark/export/${encodeURIComponent(filename)}`,
};
