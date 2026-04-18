"use client";

import { Activity, AlertTriangle, Database, Newspaper, Send, Users } from "lucide-react";

import { StatCard } from "@/components/cards/stat-card";
import { StatusCard } from "@/components/cards/status-card";
import { PageContainer } from "@/components/layout/page-container";
import { useOverview } from "@/hooks/use-overview";

function formatNumber(value: number | undefined) {
  return (value ?? 0).toLocaleString("id-ID");
}

export default function OverviewPage() {
  const { data, isLoading } = useOverview();
  const metricCards = [
    { icon: Users, label: "Total Users", value: data?.total_users ?? 0 },
    { icon: Activity, label: "Active Users", value: data?.active_users ?? 0 },
    { icon: Newspaper, label: "News Today", value: data?.news_today ?? 0 },
    { icon: AlertTriangle, label: "Errors Today", value: data?.errors_today ?? 0 },
  ];

  return (
    <PageContainer title="Overview" description="Ringkasan bot, koleksi berita saham, pengiriman Telegram, dan error operasional.">
      <section className="grid gap-4 xl:grid-cols-[0.9fr_1.1fr]">
        <div className="rounded-lg border border-line bg-gradient-to-br from-white via-mint/30 to-sun/20 p-5 shadow-sm">
          <div className="flex h-full flex-col justify-between gap-6">
            <div className="flex items-start gap-3">
              <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-lg bg-accent text-white">
                <Database className="h-5 w-5" />
              </div>
              <div>
                <p className="text-sm font-semibold uppercase tracking-wide text-accent">Operational snapshot</p>
                <p className="mt-2 text-sm leading-6 text-muted">
                  Dashboard ini fokus ke status user, artikel hari ini, pengiriman, dan error terbaru.
                </p>
              </div>
            </div>

            <div className="grid grid-cols-3 gap-3">
              <div className="rounded-lg border border-white/70 bg-white/75 p-3 shadow-sm">
                <p className="text-xs font-medium text-muted">News</p>
                <p className="mt-1 text-2xl font-semibold">{formatNumber(data?.news_today)}</p>
              </div>
              <div className="rounded-lg border border-white/70 bg-white/75 p-3 shadow-sm">
                <p className="text-xs font-medium text-muted">Sent</p>
                <p className="mt-1 text-2xl font-semibold">{formatNumber(data?.sent_today)}</p>
              </div>
              <div className="rounded-lg border border-white/70 bg-white/75 p-3 shadow-sm">
                <p className="text-xs font-medium text-muted">Errors</p>
                <p className="mt-1 text-2xl font-semibold text-danger">{formatNumber(data?.errors_today)}</p>
              </div>
            </div>
          </div>
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          {metricCards.map((metric) => (
            <StatCard
              icon={metric.icon}
              key={metric.label}
              label={metric.label}
              loading={isLoading}
              value={metric.value}
            />
          ))}
        </div>
      </section>

      <section className="grid gap-4 xl:grid-cols-[0.7fr_0.7fr_1.2fr]">
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-1">
          <StatusCard label="New Users Today" value={data?.new_users_today ?? 0} />
          <StatusCard label="Inactive Users" value={data?.inactive_users ?? 0} />
        </div>
        <div className="rounded-lg border border-line bg-gradient-to-br from-white via-mint/30 to-white p-5 shadow-sm">
          <div className="flex h-full flex-col justify-between gap-5">
            <div className="flex items-center justify-between gap-3">
              <div>
                <h3 className="text-lg font-semibold">Delivery</h3>
                <p className="text-sm text-muted">Pengiriman hari ini.</p>
              </div>
              <div className="rounded-lg bg-accent p-2 text-white shadow-sm">
                <Send className="h-5 w-5" />
              </div>
            </div>
            <div>
              <p className="text-4xl font-semibold">{formatNumber(data?.sent_today)}</p>
              <p className="mt-1 text-sm text-muted">artikel terkirim</p>
            </div>
          </div>
        </div>
        <section className="rounded-lg border border-line bg-gradient-to-br from-white via-surface to-danger/10 p-5 shadow-sm">
          <div className="mb-4 flex items-center justify-between gap-3">
            <div>
              <h3 className="text-lg font-semibold">Recent Errors</h3>
              <p className="text-sm text-muted">Error terbaru dari worker dan API.</p>
            </div>
            <AlertTriangle className="h-5 w-5 text-danger" />
          </div>
          <div className="space-y-2">
            {data?.recent_errors?.length ? (
              data.recent_errors.map((error) => (
                <div className="rounded-lg border border-line bg-white/80 p-3 shadow-sm" key={error.id}>
                  <p className="text-sm font-semibold">{error.module}</p>
                  <p className="mt-1 line-clamp-2 text-sm text-muted">{error.error_message}</p>
                </div>
              ))
            ) : (
              <p className="rounded-lg bg-surface p-3 text-sm text-muted">Tidak ada error terbaru.</p>
            )}
          </div>
        </section>
      </section>
    </PageContainer>
  );
}
