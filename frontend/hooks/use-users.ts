import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api } from "@/lib/api";
import type { TelegramUser } from "@/types/user";

type UserPreferencePayload = {
  quiet_start_hour: number;
  quiet_end_hour: number;
  max_news_per_day: number;
};

export function useUsers() {
  return useQuery({
    queryKey: ["users"],
    queryFn: async () => {
      const { data } = await api.get<TelegramUser[]>("/users");
      return data;
    },
  });
}

export function useUpdateUserPreferences() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({ userId, payload }: { userId: number; payload: UserPreferencePayload }) => {
      const { data } = await api.patch<TelegramUser>(`/users/${userId}/preferences`, payload);
      return data;
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["users"] });
    },
  });
}
