"use client";

import { useEffect, useState } from "react";
import { Activity, CheckCircle2, Database, Mail, RefreshCw, Server, XCircle } from "lucide-react";

interface HealthResponse {
  status: "ok" | "degraded";
  app: string;
  environment: string;
  database: string;
  redis: string;
}

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";

function StatusBadge({ ok, label }: { ok: boolean; label: string }) {
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-medium ${
        ok ? "bg-emerald-50 text-emerald-700" : "bg-amber-50 text-amber-700"
      }`}
    >
      {ok ? <CheckCircle2 className="h-3.5 w-3.5" /> : <XCircle className="h-3.5 w-3.5" />}
      {label}
    </span>
  );
}

export default function HomePage() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const fetchHealth = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${API_URL}/health`, { cache: "no-store" });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data: HealthResponse = await res.json();
      setHealth(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Backend unreachable");
      setHealth(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void fetchHealth();
  }, []);

  return (
    <main className="mx-auto max-w-4xl px-6 py-12">
      <div className="flex items-center justify-between border-b border-slate-200 pb-6">
        <div>
          <span className="inline-block rounded-md bg-brand-50 px-2.5 py-1 text-xs font-semibold text-brand-700">
            Phase 0 — Foundation Shell
          </span>
          <h1 className="mt-2 text-3xl font-bold tracking-tight text-slate-900">
            DinePilot AI
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            Intelligent Restaurant Management &amp; Bilingual (English / Hindi) Voice Agent
          </p>
        </div>

        <button
          onClick={fetchHealth}
          disabled={loading}
          className="inline-flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 shadow-sm hover:bg-slate-50 disabled:opacity-50"
        >
          <RefreshCw className={`h-4 w-4 ${loading ? "animate-spin" : ""}`} />
          Refresh Status
        </button>
      </div>

      <section className="mt-8 grid gap-4 sm:grid-cols-3">
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="flex items-center justify-between">
            <span className="flex items-center gap-2 text-sm font-semibold text-slate-800">
              <Server className="h-4 w-4 text-brand-600" /> FastAPI Backend
            </span>
            <StatusBadge
              ok={Boolean(health)}
              label={health ? health.status.toUpperCase() : error ? "OFFLINE" : "CHECKING"}
            />
          </div>
          <p className="mt-3 text-xs text-slate-500">
            Endpoint: <code className="rounded bg-slate-100 px-1 py-0.5">{API_URL}/health</code>
          </p>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="flex items-center justify-between">
            <span className="flex items-center gap-2 text-sm font-semibold text-slate-800">
              <Database className="h-4 w-4 text-brand-600" /> PostgreSQL 16
            </span>
            <StatusBadge
              ok={health?.database === "ok"}
              label={health?.database === "ok" ? "CONNECTED" : "UNAVAILABLE"}
            />
          </div>
          <p className="mt-3 text-xs text-slate-500">
            Primary ACID store with <code>btree_gist</code> locking
          </p>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="flex items-center justify-between">
            <span className="flex items-center gap-2 text-sm font-semibold text-slate-800">
              <Activity className="h-4 w-4 text-brand-600" /> Redis 7
            </span>
            <StatusBadge
              ok={health?.redis === "ok"}
              label={health?.redis === "ok" ? "CONNECTED" : "UNAVAILABLE"}
            />
          </div>
          <p className="mt-3 text-xs text-slate-500">
            Session memory &amp; real-time dashboard Pub/Sub
          </p>
        </div>
      </section>

      <section className="mt-8 rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-base font-semibold text-slate-900">Developer Quick Links ($0 Local Stack)</h2>
        <div className="mt-4 grid gap-3 sm:grid-cols-2">
          <a
            href="http://localhost:8000/docs"
            target="_blank"
            rel="noreferrer"
            className="flex items-center justify-between rounded-lg border border-slate-200 p-3 text-sm hover:border-brand-500 hover:bg-brand-50/40"
          >
            <span className="font-medium text-slate-800">Swagger / OpenAPI Docs</span>
            <span className="text-xs text-slate-500">localhost:8000/docs</span>
          </a>
          <a
            href="http://localhost:8025"
            target="_blank"
            rel="noreferrer"
            className="flex items-center justify-between rounded-lg border border-slate-200 p-3 text-sm hover:border-brand-500 hover:bg-brand-50/40"
          >
            <span className="flex items-center gap-2 font-medium text-slate-800">
              <Mail className="h-4 w-4 text-brand-600" /> Mailpit Email Inbox
            </span>
            <span className="text-xs text-slate-500">localhost:8025</span>
          </a>
        </div>
      </section>
    </main>
  );
}
