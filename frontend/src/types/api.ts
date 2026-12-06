export type ComponentType =
  | 'engine_block'
  | 'battery'
  | 'battery_terminal'
  | 'hose'
  | 'belt'
  | 'connector'
  | 'clamp'
  | 'cap'
  | 'bolt';

export type DefectCategory =
  | 'none'
  | 'missing_component'
  | 'misplaced_component'
  | 'visible_damage'
  | 'abnormal_appearance';

export type DefectType =
  | 'none'
  | 'missing_bolt'
  | 'missing_cap'
  | 'missing_clamp'
  | 'displaced_hose'
  | 'misplaced_connector'
  | 'cracked_belt'
  | 'damaged_hose'
  | 'oil_stain'
  | 'corroded_terminal';

export type DifficultyLevel = 'easy' | 'medium' | 'hard';

export type QuestionCategory =
  | 'defect_presence'
  | 'defect_identification'
  | 'localization'
  | 'component_identification'
  | 'comparative_reasoning'
  | 'evidence_explanation'
  | 'normal_vs_abnormal';

export type EvaluationMode = 'live_nvidia' | 'offline_validation';

export interface BoundingBox {
  x: number;
  y: number;
  width: number;
  height: number;
}

export interface ComponentSpec {
  component_id: string;
  component_type: ComponentType;
  label: string;
  bbox: BoundingBox;
  normal_state: string;
  present: boolean;
  attributes: Record<string, unknown>;
}

export interface SceneMetadata {
  scene_id: string;
  random_seed: number;
  width: number;
  height: number;
  background_style: string;
  lighting_mode: string;
  lighting_brightness: number;
  camera_offset_x: number;
  camera_offset_y: number;
  scale_factor: number;
  components: ComponentSpec[];
}

export interface DefectMetadata {
  defect_id: string;
  defect_category: DefectCategory;
  defect_type: DefectType;
  component_id: string;
  component_type?: ComponentType | null;
  original_coordinates?: BoundingBox | null;
  modified_coordinates?: BoundingBox | null;
  bounding_box?: BoundingBox | null;
  severity: 'none' | 'low' | 'medium' | 'high';
  description: string;
  visual_evidence: string;
  image_filename: string;
  random_seed: number;
}

export interface GroundTruth {
  answer: string;
  accepted_aliases: string[];
  defect_present: boolean;
  defect_category: DefectCategory;
  defect_type: DefectType;
  component: string;
  location: string;
  bounding_box?: BoundingBox | null;
  visual_evidence: string;
}

export interface VisualTask {
  task_id: string;
  image: string;
  scene_type: string;
  defect_present: boolean;
  defect_category: DefectCategory;
  defect_type: DefectType;
  component: string;
  bounding_box?: BoundingBox | null;
  question: string;
  question_category: QuestionCategory;
  difficulty: DifficultyLevel;
  random_seed: number;
  ground_truth: GroundTruth;
  scene_metadata: SceneMetadata;
  defect_metadata?: DefectMetadata | null;
  validation_status: string;
  validation_errors: string[];
  pair_id?: string | null;
  counterfactual_role?: 'normal' | 'faulty' | null;
  normal_task_id?: string | null;
  faulty_task_id?: string | null;
}

export interface CounterfactualPair {
  pair_id: string;
  random_seed: number;
  defect_type: DefectType;
  difficulty: DifficultyLevel;
  normal_task_id: string;
  faulty_task_id: string;
  normal_task: VisualTask;
  faulty_task: VisualTask;
  created_at: string;
}

export interface VisualValidationResult {
  valid: boolean;
  task_id: string;
  pair_id?: string | null;
  defect_type: DefectType;
  structural_checks_passed: boolean;
  pixel_checks_passed?: boolean | null;
  pair_checks_passed?: boolean | null;
  ground_truth_checks_passed: boolean;
  roi_mean_delta?: number | null;
  roi_changed_fraction?: number | null;
  outside_changed_fraction?: number | null;
  evidence: string;
  errors: string[];
  limitations_note: string;
}

export interface NormalizedPrediction {
  raw_text: string;
  defect_present?: boolean | null;
  defect_category?: string | null;
  defect_type?: string | null;
  component?: string | null;
  location_label?: string | null;
  predicted_bbox?: BoundingBox | null;
  explanation: string;
  short_answer: string;
}

export interface EvaluationResult {
  task_id: string;
  mode: EvaluationMode;
  model_name: string;
  success: boolean;
  error_message?: string | null;
  latency_ms: number;
  raw_response: string;
  normalized_prediction?: NormalizedPrediction | null;
  detection_correct?: boolean | null;
  classification_correct?: boolean | null;
  component_correct?: boolean | null;
  localization_iou?: number | null;
  localization_correct?: boolean | null;
  explanation_score?: number | null;
  overall_correct: boolean;
  difficulty: DifficultyLevel;
  defect_type: DefectType;
  question_category: QuestionCategory;
  timestamp: string;
}

export interface BenchmarkSummary {
  total_tasks: number;
  evaluated_tasks: number;
  api_failures: number;
  correct_predictions: number;
  incorrect_predictions: number;
  overall_accuracy: number | null;
  detection_accuracy: number | null;
  classification_accuracy: number | null;
  component_accuracy: number | null;
  localization_accuracy: number | null;
  mean_localization_iou: number | null;
  avg_latency_ms: number | null;
  confusion_matrix?: { tp: number; fp: number; tn: number; fn: number };
  precision?: number | null;
  recall?: number | null;
  f1_score?: number | null;
  false_positive_rate?: number | null;
  false_negative_rate?: number | null;
  by_difficulty: Record<string, { count: number; correct: number; accuracy: number }>;
  by_defect_type: Record<string, { count: number; correct: number; accuracy: number }>;
}

export interface HealthResponse {
  status: string;
  nvidia_configured: boolean;
  nvidia_ready: boolean;
  nvidia_status_message: string;
  nvidia_model: string;
  nvidia_base_url: string;
  total_tasks: number;
  validated_tasks: number;
  saved_benchmark_runs: number;
  latest_benchmark_summary?: BenchmarkSummary | null;
}

export interface InspectionObservation {
  success: boolean;
  model_name: string;
  latency_ms: number;
  observed_components: string[];
  suspected_abnormalities: string[];
  approximate_location: string;
  visual_evidence: string;
  confidence_note: string;
  recommended_followup: string[];
  raw_response: string;
  error_message?: string | null;
  disclaimer: string;
}

export interface InspectionApiResponse {
  observation: InspectionObservation;
  markdown_report: string;
  image_name: string;
}

export interface BenchmarkRunEntry {
  filename: string;
  csv_filename?: string | null;
  generated_at?: string | null;
  summary: BenchmarkSummary;
  results?: EvaluationResult[];
}
