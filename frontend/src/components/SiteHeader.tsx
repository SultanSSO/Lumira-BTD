"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";

import type { UserState } from "@/lib/types";

const NAV = [
  { href: "/katalog", label: "Katalog" },
  { href: "/#cara-kerja", label: "Cara kerja" },
];

export function SiteHeader() {
  const pathname = usePathname();
  const [state, setState] = useState<UserState | null>(null);

  useEffect(() => {
    fetch("/api/auth/me", { credentials: "include" })
      .then((response) => (response.ok ? response.json() : null))
      .then((data) => setState(data))
      .catch(() => setState(null));
  }, [pathname]);

  const links = [...NAV];
  if (state) {
    links.push({ href: "/hasil", label: "Hasil" });
    links.push({ href: "/riwayat", label: "Riwayat" });
  }

  return (
    <header className="sticky top-0 z-40 border-b border-line bg-paper/95 backdrop-blur">
      <div className="container-page flex h-16 items-center justify-between gap-6">
        <Link href="/" className="flex items-center gap-3" aria-label="Lumira, ke beranda">
          <span className="flex h-9 w-9 items-center justify-center bg-ink font-display text-lg text-paper">L</span>
          <span className="font-display text-xl font-semibold tracking-tight">Lumira</span>
        </Link>

        <nav className="hidden items-center gap-7 text-sm font-medium md:flex">
          {links.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className={
                link.href.startsWith("/") && !link.href.includes("#") && pathname.startsWith(link.href)
                  ? "text-clay"
                  : "text-ink/70 transition-colors hover:text-ink"
              }
            >
              {link.label}
            </Link>
          ))}
        </nav>

        <div className="flex items-center gap-3">
          <Link href="/katalog" className="text-sm font-medium text-ink/70 hover:text-ink md:hidden">
            Katalog
          </Link>
          {state ? (
            <Link href="/akun" className="btn btn-outline !px-4 !py-2">
              {state.profile.nickname || "Akun"}
            </Link>
          ) : (
            <Link href="/masuk" className="btn btn-primary !px-4 !py-2">
              Masuk
            </Link>
          )}
        </div>
      </div>
    </header>
  );
}
