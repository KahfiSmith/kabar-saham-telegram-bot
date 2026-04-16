export type Article = {
  id: number;
  title: string;
  url: string;
  source: string;
  published_at: string | null;
  collected_at: string;
  summary: string | null;
  status: string;
};
