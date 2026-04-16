import { useQuery } from "@tanstack/react-query";

import { api } from "@/lib/api";
import type { TelegramUser } from "@/types/user";

export function useUsers() {
  return useQuery({
    queryKey: ["users"],
    queryFn: async () => {
      const { data } = await api.get<TelegramUser[]>("/users");
      return data;
    },
  });
}
