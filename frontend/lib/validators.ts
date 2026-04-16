import { z } from "zod";

export const announcementValidator = z.object({
  title: z.string().min(1),
  message: z.string().min(1),
  type: z.string().min(1),
});
