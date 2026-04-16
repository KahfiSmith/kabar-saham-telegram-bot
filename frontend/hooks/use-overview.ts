import { useQuery } from "@tanstack/react-query";

import { api } from "@/lib/api";
import type { Overview } from "@/types/overview";

export function useOverview() {
  return useQuery({
    queryKey: ["overview"],
    queryFn: async () => {
      const { data } = await api.get<Overview>("/overview");
      return data;
    },
  });
}
