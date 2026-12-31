import { ArrowDownRight, ArrowRight, BookOpen, FileText, LoaderCircle, MessageCircle, Sparkles } from "lucide-react";
import { Link } from "react-router-dom";

import { useAppData } from "../hooks/useAppData";

function formatDate(value: string) {
  return new Intl.DateTimeFormat(undefined, { month: "short", day: "numeric" }).format(new Date(value));
}

function Dashboard() {
  const { documents, questionsAsked, isLoadingDocuments, documentsError } = useAppData();
  const chunkCount = documents.reduce((total, document) => total + document.total_chunks, 0);
  const stats = [
    { label: "Documents added", value: isLoadingDocuments ? "…" : documents.length, note: "Saved in your library", icon: FileText, tone: "blue" },
    { label: "Questions explored", value: questionsAsked, note: "In this session", icon: MessageCircle, tone: "violet" },
    { label: "Study chunks", value: isLoadingDocuments ? "…" : chunkCount, note: "From saved documents", icon: BookOpen, tone: "emerald" },
  ];

  return (
    <div className="space-y-8">
      <section className="relative overflow-hidden rounded-3xl border border-blue-100 bg-white p-6 shadow-sm sm:p-8 lg:p-10">
        <div className="pointer-events-none absolute -right-10 -top-16 size-64 rounded-full bg-blue-50" />
        <div className="relative max-w-2xl">
          <div className="mb-4 inline-flex items-center gap-2 rounded-full border border-blue-100 bg-blue-50 px-3 py-1.5 text-xs font-semibold text-blue-700">
            <Sparkles size={14} /> Your study space
          </div>
          <h2 className="text-3xl font-semibold tracking-tight text-slate-950 sm:text-4xl">Make your lecture notes work for you.</h2>
          <p className="mt-3 max-w-xl text-sm leading-6 text-slate-600 sm:text-base">Bring your course material together, then ask focused questions and follow answers back to their sources.</p>
          <div className="mt-6 flex flex-wrap gap-3">
            <Link to="/documents" className="inline-flex items-center gap-2 rounded-xl bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-blue-700 focus:outline-none focus:ring-4 focus:ring-blue-100">
              Add lecture PDF <ArrowRight size={16} />
            </Link>
            <Link to="/assistant" className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-semibold text-slate-700 transition hover:bg-slate-50">
              Ask a question <MessageCircle size={16} />
            </Link>
          </div>
        </div>
      </section>

      <section aria-label="Session activity" className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        {stats.map(({ label, value, note, icon: Icon, tone }) => (
          <article key={label} className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
            <div className="flex items-start justify-between">
              <div>
                <p className="text-sm font-medium text-slate-500">{label}</p>
                <p className="mt-3 text-3xl font-semibold tracking-tight text-slate-950">{value}</p>
              </div>
              <div className={`flex size-10 items-center justify-center rounded-xl ${tone === "blue" ? "bg-blue-50 text-blue-700" : tone === "violet" ? "bg-violet-50 text-violet-700" : "bg-emerald-50 text-emerald-700"}`}>
                <Icon size={19} />
              </div>
            </div>
            <p className="mt-3 text-xs text-slate-400">{note}</p>
          </article>
        ))}
      </section>

      <section className="grid gap-6 xl:grid-cols-[minmax(0,1.45fr)_minmax(280px,0.8fr)]">
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6">
          <div className="mb-5 flex items-center justify-between gap-4">
            <div>
              <h2 className="font-semibold text-slate-950">Recent documents</h2>
              <p className="mt-1 text-sm text-slate-500">Recently added to your library</p>
            </div>
            <Link to="/documents" className="inline-flex shrink-0 items-center gap-1 text-sm font-semibold text-blue-700 hover:text-blue-800">View all <ArrowRight size={15} /></Link>
          </div>
          {isLoadingDocuments ? (
            <div className="flex min-h-32 items-center justify-center gap-2 text-sm text-slate-500"><LoaderCircle size={16} className="animate-spin" />Loading saved documents…</div>
          ) : documentsError ? (
            <p role="alert" className="rounded-xl border border-red-100 bg-red-50 p-3 text-sm text-red-700">{documentsError}</p>
          ) : documents.length === 0 ? (
            <div className="rounded-xl border border-dashed border-slate-200 bg-slate-50/70 px-5 py-8 text-center">
              <div className="mx-auto flex size-11 items-center justify-center rounded-xl bg-white text-slate-400 shadow-sm"><FileText size={20} /></div>
              <p className="mt-3 text-sm font-medium text-slate-700">Your session is ready for its first lecture</p>
              <p className="mt-1 text-xs text-slate-500">Upload a PDF to make its content available to the assistant.</p>
              <Link to="/documents" className="mt-4 inline-flex items-center gap-1 text-sm font-semibold text-blue-700">Upload a document <ArrowRight size={14} /></Link>
            </div>
          ) : (
            <div className="divide-y divide-slate-100">
              {documents.slice(0, 4).map((document) => (
                <div key={document.document_id} className="flex items-center gap-3 py-3 first:pt-0 last:pb-0">
                  <div className="flex size-10 shrink-0 items-center justify-center rounded-xl bg-blue-50 text-blue-700"><FileText size={18} /></div>
                  <div className="min-w-0 flex-1">
                    <p className="truncate text-sm font-medium text-slate-800">{document.filename}</p>
                    <p className="mt-1 text-xs text-slate-500">{document.total_pages} pages · {document.total_chunks} chunks · added {formatDate(document.created_at)}</p>
                  </div>
                  <span className="rounded-full bg-emerald-50 px-2.5 py-1 text-[11px] font-semibold capitalize text-emerald-700">{document.ingestion_status}</span>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6">
          <div className="mb-5">
            <h2 className="font-semibold text-slate-950">Pick up where you need</h2>
            <p className="mt-1 text-sm text-slate-500">Move between your material and the conversation.</p>
          </div>
          <div className="space-y-3">
            <Link to="/documents" className="group flex items-center gap-3 rounded-xl border border-slate-200 p-4 transition hover:border-blue-200 hover:bg-blue-50/40">
              <div className="flex size-10 items-center justify-center rounded-xl bg-blue-50 text-blue-700"><FileText size={18} /></div>
              <div className="min-w-0 flex-1"><p className="text-sm font-semibold text-slate-800">Browse your documents</p><p className="mt-0.5 text-xs text-slate-500">Upload and review session files</p></div>
              <ArrowRight size={16} className="text-slate-400 transition group-hover:translate-x-0.5 group-hover:text-blue-700" />
            </Link>
            <Link to="/assistant" className="group flex items-center gap-3 rounded-xl border border-slate-200 p-4 transition hover:border-blue-200 hover:bg-blue-50/40">
              <div className="flex size-10 items-center justify-center rounded-xl bg-violet-50 text-violet-700"><MessageCircle size={18} /></div>
              <div className="min-w-0 flex-1"><p className="text-sm font-semibold text-slate-800">Ask about a topic</p><p className="mt-0.5 text-xs text-slate-500">Get an answer with lecture sources</p></div>
              <ArrowDownRight size={16} className="text-slate-400 transition group-hover:translate-x-0.5 group-hover:text-blue-700" />
            </Link>
          </div>
          <p className="mt-4 text-xs leading-5 text-slate-400">Document totals and recent files come from your saved library. Question counts are for this browser session.</p>
        </div>
      </section>
    </div>
  );
}

export default Dashboard;
