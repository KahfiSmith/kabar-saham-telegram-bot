import { useQuery } from "@tanstack/react-query";

import { api } from "@/lib/api";
import type { ArticlePage } from "@/types/article";

export function useNews({ limit, offset }: { limit: number; offset: number }) {
  return useQuery({
    placeholderData: (previousData) => previousData,
    queryKey: ["news", limit, offset],
    queryFn: async () => {
      const { data } = await api.get<ArticlePage>("/news", {
        params: {
          limit,
          offset,
        },
      });
      return data;
    },
  });
}
