"use client";

import { BarChart3, Bell, Newspaper, Settings, TriangleAlert, Users } from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import { usePathname } from "next/navigation";

import { cn } from "@/lib/utils";

const navItems = [
  { href: "/", label: "Overview", icon: BarChart3 },
  { href: "/users", label: "Users", icon: Users },
  { href: "/news", label: "News", icon: Newspaper },
  { href: "/errors", label: "Error Logs", icon: TriangleAlert },
  { href: "/announcements", label: "Announcements", icon: Bell },
  { href: "/settings", label: "Settings", icon: Settings },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="border-line bg-white/95 backdrop-blur lg:fixed lg:inset-y-0 lg:left-0 lg:w-64 lg:border-r">
      <div className="flex h-full flex-col gap-6 p-4">
        <div className="rounded-lg border border-line bg-surface p-4">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center">
              <Image src="/brand/kabar-saham.svg" alt="Kabar Saham" width={32} height={32} priority />
            </div>
            <div>
              <p className="text-sm text-muted">Monitoring</p>
              <p className="text-lg font-semibold">Kabar Saham</p>
            </div>
          </div>
        </div>
        <nav className="flex gap-2 overflow-x-auto lg:flex-col lg:overflow-visible">
          {navItems.map((item) => {
            const Icon = item.icon;
            const active = item.href === "/" ? pathname === item.href : pathname.startsWith(item.href);
            return (
              <Link
                key={item.href}
                href={item.href}
                className={cn(
                  "flex min-w-fit items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition",
                  active ? "bg-accent hover:bg-accent" : "text-muted hover:bg-surface hover:text-ink",
                )}
              >
                <Icon className={cn("h-4 w-4", active ? "text-white" : "text-muted")} />
                <span className={active ? "text-white" : "text-muted"}>{item.label}</span>
              </Link>
            );
          })}
        </nav>
      </div>
    </aside>
  );
}
