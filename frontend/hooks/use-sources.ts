import { useQuery } from "@tanstack/react-query";

import { api } from "@/lib/api";
import type { Source } from "@/types/source";

export function useSources() {
  return useQuery({
    queryKey: ["sources"],
    queryFn: async () => {
      const { data } = await api.get<Source[]>("/sources");
      return data;
    },
  });
}
