export type Announcement = {
  id: number;
  message: string;
  type: string;
  status: string;
  created_at: string;
  sent_at: string | null;
};
