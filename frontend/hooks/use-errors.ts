import { useQuery } from "@tanstack/react-query";

import { api } from "@/lib/api";
import type { ErrorLog } from "@/types/error";

export function useErrors() {
  return useQuery({
    queryKey: ["errors"],
    queryFn: async () => {
      const { data } = await api.get<ErrorLog[]>("/errors");
      return data;
    },
  });
}
