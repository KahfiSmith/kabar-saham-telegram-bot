"use client";

import { Line, LineChart, ResponsiveContainer, XAxis, YAxis } from "recharts";

export function UserGrowthChart({ data }: { data: Array<{ date: string; users: number }> }) {
  return (
    <div className="h-64 rounded-lg border border-line bg-white p-4">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data}>
          <XAxis dataKey="date" />
          <YAxis />
          <Line type="monotone" dataKey="users" stroke="#0f7b6c" strokeWidth={2} dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
