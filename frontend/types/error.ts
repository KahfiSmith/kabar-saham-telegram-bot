export type ErrorLog = {
  id: number;
  module: string;
  error_message: string;
  detail: string | null;
  created_at: string;
  resolved: boolean;
};
