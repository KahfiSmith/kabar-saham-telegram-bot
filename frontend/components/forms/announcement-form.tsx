"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { isAxiosError } from "axios";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { useCreateAnnouncement, useSendAnnouncement } from "@/hooks/use-announcements";

const schema = z.object({
  message: z.string().min(1),
  type: z.string().min(1),
});

type FormValues = z.infer<typeof schema>;

export function AnnouncementForm() {
  const createAnnouncement = useCreateAnnouncement();
  const sendAnnouncement = useSendAnnouncement();
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const { register, handleSubmit, reset } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { message: "", type: "info" },
  });

  function getErrorMessage(error: unknown) {
    if (isAxiosError(error)) {
      if (error.response?.status === 422) {
        return "Payload tidak sesuai dengan backend. Pastikan backend Heroku sudah dideploy dan migration sudah jalan.";
      }
      if (error.response?.status) {
        return `Gagal memproses announcement. Backend mengembalikan status ${error.response.status}.`;
      }
      return "Gagal terhubung ke backend. Cek API URL, koneksi, atau CORS.";
    }

    return "Gagal memproses announcement. Cek token/chat Telegram atau error logs.";
  }

  async function onSaveDraft(values: FormValues) {
    try {
      setErrorMessage(null);
      await createAnnouncement.mutateAsync(values);
      reset();
    } catch (error) {
      setErrorMessage(getErrorMessage(error));
    }
  }

  async function onSendNow(values: FormValues) {
    try {
      setErrorMessage(null);
      const announcement = await createAnnouncement.mutateAsync(values);
      await sendAnnouncement.mutateAsync(announcement.id);
      reset();
    } catch (error) {
      setErrorMessage(getErrorMessage(error));
    }
  }

  const busy = createAnnouncement.isPending || sendAnnouncement.isPending;

  return (
    <form className="grid gap-4 rounded-lg border border-line bg-white p-5 shadow-sm" onSubmit={handleSubmit(onSaveDraft)}>
      <label className="grid gap-2 text-sm font-medium">
        Type
        <input className="rounded-lg border border-line bg-surface px-3 py-2 outline-none focus:border-accent" {...register("type")} />
      </label>
      <label className="grid gap-2 text-sm font-medium">
        Description
        <textarea className="min-h-28 rounded-lg border border-line bg-surface px-3 py-2 outline-none focus:border-accent" {...register("message")} />
      </label>
      {errorMessage && (
        <p className="rounded-lg bg-[#ffe1df] px-3 py-2 text-sm font-medium text-danger">
          {errorMessage}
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
