"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { useCreateAnnouncement, useSendAnnouncement } from "@/hooks/use-announcements";

const schema = z.object({
  title: z.string().min(1),
  message: z.string().min(1),
  type: z.string().min(1),
});

type FormValues = z.infer<typeof schema>;

export function AnnouncementForm() {
  const createAnnouncement = useCreateAnnouncement();
  const sendAnnouncement = useSendAnnouncement();
  const { register, handleSubmit, reset } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { title: "", message: "", type: "info" },
  });

  async function onSaveDraft(values: FormValues) {
    await createAnnouncement.mutateAsync(values);
    reset();
  }

  async function onSendNow(values: FormValues) {
    const announcement = await createAnnouncement.mutateAsync(values);
    await sendAnnouncement.mutateAsync(announcement.id);
    reset();
  }

  const busy = createAnnouncement.isPending || sendAnnouncement.isPending;

  return (
    <form className="grid gap-4 rounded-lg border border-line bg-white p-5 shadow-sm" onSubmit={handleSubmit(onSaveDraft)}>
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
      {(createAnnouncement.error || sendAnnouncement.error) && (
        <p className="rounded-lg bg-[#ffe1df] px-3 py-2 text-sm font-medium text-danger">
          Gagal memproses announcement. Cek token/chat Telegram atau error logs.
        </p>
      )}
      <div className="flex flex-wrap gap-3">
        <button
          className="rounded-lg border border-line bg-white px-4 py-2 text-sm font-semibold text-ink disabled:opacity-60"
          disabled={busy}
          type="submit"
        >
          {createAnnouncement.isPending ? "Saving..." : "Save Draft"}
        </button>
        <button
          className="rounded-lg bg-accent px-4 py-2 text-sm font-semibold text-white disabled:opacity-60"
          disabled={busy}
          onClick={handleSubmit(onSendNow)}
          type="button"
        >
          {sendAnnouncement.isPending ? "Sending..." : "Send Now"}
        </button>
      </div>
    </form>
  );
}
