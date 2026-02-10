export type HintState = 'locked' | 'available' | 'unlocking' | 'unlocked';

export interface HintItem {
  id: string;
  sequence_order: number;
  cost: string;
  content?: string;
  unlock_after_minutes?: number;
  unlock_after_attempts?: number;
  unlock_after_hint_id?: string;
}

export interface HintListResponse {
  hints: HintItem[];
}
