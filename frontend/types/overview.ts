import type { Article } from "@/types/article";
import type { ErrorLog } from "@/types/error";

export type Overview = {
  total_users: number;
  new_users_today: number;
  active_users: number;
  idle_users: number;
  inactive_users: number;
  news_today: number;
  sent_today: number;
  errors_today: number;
  recent_news: Article[];
  recent_errors: ErrorLog[];
};
