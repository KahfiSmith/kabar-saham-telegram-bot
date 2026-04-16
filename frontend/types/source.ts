export type Source = {
  id: number;
  name: string;
  type: string;
  url: string;
  is_active: boolean;
  last_checked_at: string | null;
  status: string;
};
