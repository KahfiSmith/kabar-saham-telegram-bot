export type TelegramUser = {
  id: number;
  telegram_user_id: number;
  username: string | null;
  first_name: string | null;
  joined_at: string;
  last_active_at: string;
  status: string;
};
