export type QuestionType = 'single' | 'multiple' | 'true_false';

export interface MCQOption {
  id: string;
  text: string;
  orderIndex?: number;
  explanation?: string;
}

export interface MCQQuestion {
  id: string;
  text: string;
  type: QuestionType;
  options: MCQOption[];
  codeSnippet?: string;
  imageUrl?: string;
}

export interface MCQConfig {
  timeLimit?: number;
  allowMultiple?: boolean;
}

export interface MCQSubmitPayload {
  question_id: string;
  selected_option_ids: string[];
  time_spent_seconds: number;
}

export interface MCQSubmitResponse {
  accepted: boolean;
  points_awarded: string;
  suspicious: Array<{ question_id: string; reasons: string[] }>;
}
