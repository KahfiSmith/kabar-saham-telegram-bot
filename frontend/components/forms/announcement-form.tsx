"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";

const schema = z.object({
  title: z.string().min(1),
  message: z.string().min(1),
  type: z.string().min(1),
});

type FormValues = z.infer<typeof schema>;

export function AnnouncementForm() {
  const { register, handleSubmit, reset } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { title: "", message: "", type: "info" },
  });

  function onSubmit(values: FormValues) {
    console.log("Announcement draft", values);
    reset();
  }

  return (
    <form className="grid gap-4 rounded-lg border border-line bg-white p-5 shadow-sm" onSubmit={handleSubmit(onSubmit)}>
      <div className="grid gap-4 md:grid-cols-2">
        <label className="grid gap-2 text-sm font-medium">
          Title
          <input className="rounded-lg border border-line bg-surface px-3 py-2 outline-none focus:border-accent" {...register("title")} />
        </label>
        <label className="grid gap-2 text-sm font-medium">
          Type
          <input className="rounded-lg border border-line bg-surface px-3 py-2 outline-none focus:border-accent" {...register("type")} />
        </label>
      </div>
      <label className="grid gap-2 text-sm font-medium">
        Message
        <textarea className="min-h-28 rounded-lg border border-line bg-surface px-3 py-2 outline-none focus:border-accent" {...register("message")} />
      </label>
      <button className="w-fit rounded-lg bg-accent px-4 py-2 text-sm font-semibold text-white" type="submit">
        Save Draft
      </button>
    </form>
  );
}
