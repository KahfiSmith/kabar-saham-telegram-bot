export type TelegramUser = {
  id: number;
  telegram_user_id: number;
  username: string | null;
  first_name: string | null;
  joined_at: string;
  last_active_at: string;
  status: string;
  quiet_start_hour: number;
  quiet_end_hour: number;
  max_news_per_day: number;
};
