import { useState } from "react";
import type { FormEvent } from "react";
import { GraduationCap, LoaderCircle, LockKeyhole, Mail } from "lucide-react";
import { Link, Navigate, useLocation, useNavigate } from "react-router-dom";

import { useAuth } from "../hooks/useAuth";

function AuthPage() {
  const isRegistering = useLocation().pathname === "/register";
  const location = useLocation();
  const navigate = useNavigate();
  const { user, isConfigured, signIn, signUp } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [confirmationRequired, setConfirmationRequired] = useState(false);

  if (user) return <Navigate to="/" replace />;

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setError("");
    setConfirmationRequired(false);
    setIsSubmitting(true);

    try {
      if (isRegistering) {
        const needsConfirmation = await signUp(email.trim(), password);
        if (needsConfirmation) {
          setConfirmationRequired(true);
        } else {
          navigate("/", { replace: true });
        }
      } else {
        await signIn(email.trim(), password);
        const from = (location.state as { from?: { pathname?: string } } | null)?.from?.pathname ?? "/";
        navigate(from, { replace: true });
      }
    } catch (authError: unknown) {
      setError(authError instanceof Error ? authError.message : "Authentication failed. Please try again.");
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <main className="flex min-h-screen items-center justify-center bg-slate-50 px-4 py-10">
      <section className="w-full max-w-md rounded-3xl border border-slate-200 bg-white p-6 shadow-sm sm:p-8">
        <div className="mb-7 flex items-center gap-3">
          <div className="flex size-11 items-center justify-center rounded-xl bg-blue-600 text-white shadow-sm shadow-blue-200"><GraduationCap size={23} /></div>
          <div><p className="text-base font-bold tracking-tight text-slate-950">UniRAG</p><p className="text-xs text-slate-500">Study with context</p></div>
        </div>

        <h1 className="text-2xl font-semibold tracking-tight text-slate-950">{isRegistering ? "Create your account" : "Welcome back"}</h1>
        <p className="mt-2 text-sm leading-6 text-slate-500">{isRegistering ? "Save your lecture library and study conversations in your personal workspace." : "Sign in to continue to your saved lectures and conversations."}</p>

        {!isConfigured && <p role="alert" className="mt-5 rounded-xl border border-amber-200 bg-amber-50 p-3 text-sm text-amber-900">Authentication needs Supabase configuration. Add the project URL and publishable key to your frontend environment file.</p>}
        {error && <p role="alert" className="mt-5 rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</p>}
        {confirmationRequired && <p role="status" className="mt-5 rounded-xl border border-emerald-200 bg-emerald-50 p-3 text-sm text-emerald-800">Check your email to confirm your account, then sign in.</p>}

        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <label className="block text-sm font-medium text-slate-700">
            Email
            <span className="relative mt-1.5 block"><Mail size={16} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" /><input required type="email" autoComplete="email" value={email} onChange={(event) => setEmail(event.target.value)} className="w-full rounded-xl border border-slate-200 bg-white py-3 pl-10 pr-3 text-sm text-slate-900 outline-none transition placeholder:text-slate-400 focus:border-blue-400 focus:ring-4 focus:ring-blue-50" placeholder="you@university.edu" /></span>
          </label>
          <label className="block text-sm font-medium text-slate-700">
            Password
            <span className="relative mt-1.5 block"><LockKeyhole size={16} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" /><input required type="password" minLength={8} autoComplete={isRegistering ? "new-password" : "current-password"} value={password} onChange={(event) => setPassword(event.target.value)} className="w-full rounded-xl border border-slate-200 bg-white py-3 pl-10 pr-3 text-sm text-slate-900 outline-none transition placeholder:text-slate-400 focus:border-blue-400 focus:ring-4 focus:ring-blue-50" placeholder="At least 8 characters" /></span>
          </label>
          <button type="submit" disabled={!isConfigured || isSubmitting} className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-blue-600 px-4 py-3 text-sm font-semibold text-white transition hover:bg-blue-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-60">
            {isSubmitting && <LoaderCircle size={16} className="animate-spin" />}{isRegistering ? "Create account" : "Sign in"}
          </button>
        </form>

        <p className="mt-6 text-center text-sm text-slate-500">
          {isRegistering ? "Already have an account? " : "New to UniRAG? "}
          <Link to={isRegistering ? "/login" : "/register"} className="font-semibold text-blue-700 hover:text-blue-800">{isRegistering ? "Sign in" : "Create an account"}</Link>
        </p>
      </section>
    </main>
  );
}

export default AuthPage;
