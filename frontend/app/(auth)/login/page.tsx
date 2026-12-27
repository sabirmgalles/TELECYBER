"use client";

import { useState } from "react";
import { api } from "@/lib/api";

export default function LoginPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const { access_token, refresh_token } = await api.login(email, password);
      localStorage.setItem("tc_access_token", access_token);
      localStorage.setItem("tc_refresh_token", refresh_token);
      window.location.href = "/overview";
    } catch (err: any) {
      setError(err.message ?? "Login failed.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-bg-0 px-4">
      <form onSubmit={handleSubmit} className="w-full max-w-sm bg-bg-1 border border-line-soft rounded-xl2 p-7">
        <div className="flex items-center gap-2.5 mb-6">
          <div className="w-9 h-9 rounded-lg bg-gradient-to-br from-brand-blue to-brand-cyan flex items-center justify-center text-sm font-extrabold text-bg-0">
            TC
          </div>
          <div>
            <div className="font-bold text-[15px]">TeleCyber Intelligence</div>
            <div className="text-[10px] text-text-2 uppercase tracking-wide">Sign in</div>
          </div>
        </div>

        {error && (
          <div className="mb-4 text-[12.5px] text-status-red bg-status-red/10 border border-status-red/30 rounded-md px-3 py-2">
            {error}
          </div>
        )}

        <label className="block text-[12px] text-text-2 mb-1.5">Professional email</label>
        <input
          type="email"
          required
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          className="w-full mb-4 rounded-lg bg-bg-2 border border-line px-3 py-2.5 text-[13px] outline-none focus:border-brand-blue"
          placeholder="you@company.com"
        />

        <label className="block text-[12px] text-text-2 mb-1.5">Password</label>
        <input
          type="password"
          required
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          className="w-full mb-5 rounded-lg bg-bg-2 border border-line px-3 py-2.5 text-[13px] outline-none focus:border-brand-blue"
          placeholder="••••••••"
        />

        <button
          type="submit"
          disabled={loading}
          className="w-full rounded-lg bg-brand-blue hover:bg-brand-blue/90 disabled:opacity-60 text-white text-[13px] font-semibold py-2.5 transition-colors"
        >
          {loading ? "Signing in…" : "Sign in"}
        </button>

        <div className="flex justify-between mt-4 text-[11.5px] text-text-2">
          <a href="/forgot-password" className="hover:text-text-0">Forgot password?</a>
          <a href="/register" className="hover:text-text-0">Create account</a>
        </div>
      </form>
    </div>
  );
}
