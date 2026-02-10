export interface ApiError {
  error: string;
  detail: string;
  request_id: string;
}

export interface PaginatedResponse<T> {
  data: T[];
  next_cursor: string | null;
}
