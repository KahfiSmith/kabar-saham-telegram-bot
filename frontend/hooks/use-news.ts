import { useQuery } from "@tanstack/react-query";

import { api } from "@/lib/api";
import type { Article } from "@/types/article";

export function useNews() {
  return useQuery({
    queryKey: ["news"],
    queryFn: async () => {
      const { data } = await api.get<Article[]>("/news");
      return data;
    },
  });
}
