import { useRef, useState } from "react";
import type { ChangeEvent, DragEvent } from "react";
import { Link } from "react-router-dom";
import { AlertCircle, CheckCircle2, FileText, LoaderCircle, MessageCircle, Upload, X } from "lucide-react";

import { useAppData } from "../hooks/useAppData";
import { getApiErrorMessage, uploadDocument } from "../services/api";

const MAX_FILE_BYTES = 10 * 1024 * 1024;

function formatFileSize(bytes: number) {
  return bytes < 1024 * 1024 ? `${(bytes / 1024).toFixed(0)} KB` : `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

function formatDate(value: string) {
  return new Intl.DateTimeFormat(undefined, { dateStyle: "medium", timeStyle: "short" }).format(new Date(value));
}

function Documents() {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const { documents, addDocument } = useAppData();
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [isDragging, setIsDragging] = useState(false);

  const selectFile = (file?: File) => {
    setError("");
    setSuccess("");
    if (!file) return;

    if (!file.name.toLowerCase().endsWith(".pdf") || (file.type && file.type !== "application/pdf")) {
      setSelectedFile(null);
      setError("Choose a PDF file to continue.");
      return;
    }
    if (file.size === 0) {
      setSelectedFile(null);
      setError("This file is empty. Choose a PDF with content.");
      return;
    }
    if (file.size > MAX_FILE_BYTES) {
      setSelectedFile(null);
      setError("This file is larger than the 10 MB limit.");
      return;
    }
    setSelectedFile(file);
  };

  const handleInputChange = (event: ChangeEvent<HTMLInputElement>) => {
    selectFile(event.target.files?.[0]);
    event.target.value = "";
  };

  const handleDrop = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    setIsDragging(false);
    selectFile(event.dataTransfer.files?.[0]);
  };

  const handleUpload = async () => {
    if (!selectedFile || isUploading) return;
    setIsUploading(true);
    setUploadProgress(0);
    setError("");
    setSuccess("");

    try {
      const document = await uploadDocument(selectedFile, setUploadProgress);
      addDocument(document);
      setSuccess(`${document.filename} is ready to study.`);
      setSelectedFile(null);
      setUploadProgress(100);
    } catch (uploadError: unknown) {
      setError(getApiErrorMessage(uploadError, "Could not reach the UniRAG API. Check that the backend is running."));
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="space-y-7">
      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6">
        <div className="mb-5 flex items-start gap-3">
          <div className="flex size-10 shrink-0 items-center justify-center rounded-xl bg-blue-50 text-blue-700"><Upload size={19} /></div>
          <div>
            <h2 className="font-semibold text-slate-950">Add a lecture PDF</h2>
            <p className="mt-1 text-sm text-slate-500">UniRAG extracts and indexes the lecture so you can ask questions about it.</p>
          </div>
        </div>

        <div
          onDragOver={(event) => { event.preventDefault(); setIsDragging(true); }}
          onDragLeave={(event) => { if (!event.currentTarget.contains(event.relatedTarget as Node | null)) setIsDragging(false); }}
          onDrop={handleDrop}
          className={`rounded-2xl border-2 border-dashed px-5 py-8 text-center transition sm:py-10 ${isDragging ? "border-blue-500 bg-blue-50" : "border-slate-300 bg-slate-50/70 hover:border-blue-300 hover:bg-blue-50/40"}`}
        >
          <div className="mx-auto flex size-12 items-center justify-center rounded-2xl bg-white text-blue-700 shadow-sm"><FileText size={22} /></div>
          <p className="mt-4 text-sm font-semibold text-slate-800">Drop a PDF here</p>
          <p className="mt-1 text-xs text-slate-500">or browse your device · PDF up to 10 MB</p>
          <button type="button" onClick={() => fileInputRef.current?.click()} disabled={isUploading} className="mt-4 rounded-xl border border-slate-200 bg-white px-4 py-2 text-sm font-semibold text-slate-700 shadow-sm transition hover:border-blue-200 hover:text-blue-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 focus-visible:ring-offset-2 disabled:opacity-50">
            Browse files
          </button>
          <input ref={fileInputRef} type="file" accept=".pdf,application/pdf" onChange={handleInputChange} className="sr-only" aria-label="Choose a PDF file" />
        </div>

        {selectedFile && (
          <div className="mt-4 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-200 p-3.5">
            <div className="flex min-w-0 items-center gap-3">
              <div className="flex size-9 shrink-0 items-center justify-center rounded-lg bg-blue-50 text-blue-700"><FileText size={18} /></div>
              <div className="min-w-0"><p className="truncate text-sm font-medium text-slate-800">{selectedFile.name}</p><p className="text-xs text-slate-500">{formatFileSize(selectedFile.size)}</p></div>
            </div>
            <div className="flex items-center gap-2">
              <button type="button" onClick={handleUpload} disabled={isUploading} className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-blue-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 focus-visible:ring-offset-2 disabled:cursor-wait disabled:opacity-60">
                {isUploading ? <><LoaderCircle size={16} className="animate-spin" />{uploadProgress >= 100 ? "Processing PDF" : `Uploading ${uploadProgress}%`}</> : <><Upload size={15} />Upload PDF</>}
              </button>
              <button type="button" onClick={() => setSelectedFile(null)} disabled={isUploading} className="rounded-lg p-2 text-slate-400 hover:bg-slate-100 hover:text-slate-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 disabled:opacity-50" aria-label="Remove selected file"><X size={17} /></button>
            </div>
          </div>
        )}

        {isUploading && <div className="mt-3 h-1.5 overflow-hidden rounded-full bg-slate-100" role="progressbar" aria-label="Upload progress" aria-valuemin={0} aria-valuemax={100} aria-valuenow={uploadProgress}><div className="h-full rounded-full bg-blue-600 transition-all" style={{ width: `${Math.max(uploadProgress, 4)}%` }} /></div>}
        {error && <p role="alert" className="mt-4 flex items-start gap-2 rounded-xl border border-red-100 bg-red-50 p-3 text-sm text-red-700"><AlertCircle size={17} className="mt-0.5 shrink-0" />{error}</p>}
        {success && <p role="status" className="mt-4 flex items-start gap-2 rounded-xl border border-emerald-100 bg-emerald-50 p-3 text-sm text-emerald-800"><CheckCircle2 size={17} className="mt-0.5 shrink-0" />{success}</p>}
      </section>

      <section>
        <div className="mb-4 flex items-end justify-between gap-4">
          <div><h2 className="font-semibold text-slate-950">Recent uploads</h2><p className="mt-1 text-sm text-slate-500">Documents uploaded during this browser session</p></div>
          <span className="rounded-full border border-slate-200 bg-white px-2.5 py-1 text-xs font-medium text-slate-600">{documents.length} {documents.length === 1 ? "document" : "documents"}</span>
        </div>

        {documents.length === 0 ? (
          <div className="rounded-2xl border border-dashed border-slate-200 bg-white px-5 py-10 text-center">
            <div className="mx-auto flex size-11 items-center justify-center rounded-xl bg-slate-50 text-slate-400"><FileText size={20} /></div>
            <p className="mt-3 text-sm font-semibold text-slate-800">No session uploads yet</p>
            <p className="mt-1 text-xs text-slate-500">Your PDF will appear here after it has been processed.</p>
          </div>
        ) : (
          <div className="space-y-3">
            {documents.map((document) => (
              <article key={document.document_id} className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm sm:p-5">
                <div className="flex flex-wrap items-start justify-between gap-4">
                  <div className="flex min-w-0 items-start gap-3">
                    <div className="flex size-10 shrink-0 items-center justify-center rounded-xl bg-blue-50 text-blue-700"><FileText size={19} /></div>
                    <div className="min-w-0"><h3 className="break-words text-sm font-semibold text-slate-900">{document.filename}</h3><p className="mt-1 text-xs text-slate-500">Added {formatDate(document.uploaded_at)}</p></div>
                  </div>
                  <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-50 px-2.5 py-1 text-xs font-semibold capitalize text-emerald-700"><CheckCircle2 size={14} />{document.ingestion_status}</span>
                </div>
                <div className="mt-4 grid grid-cols-2 gap-3 border-t border-slate-100 pt-4 sm:grid-cols-3">
                  <div><p className="text-[11px] font-medium uppercase tracking-wide text-slate-400">Pages</p><p className="mt-1 text-sm font-semibold text-slate-800">{document.total_pages}</p></div>
                  <div><p className="text-[11px] font-medium uppercase tracking-wide text-slate-400">Chunks</p><p className="mt-1 text-sm font-semibold text-slate-800">{document.total_chunks}</p></div>
                  <div><p className="text-[11px] font-medium uppercase tracking-wide text-slate-400">File size</p><p className="mt-1 text-sm font-semibold text-slate-800">{formatFileSize(document.metadata.file_size_bytes)}</p></div>
                </div>
                <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
                  <span className="truncate text-xs text-slate-400" title={document.document_id}>ID · {document.document_id}</span>
                  <Link to="/assistant" state={{ documentId: document.document_id }} className="inline-flex items-center gap-2 rounded-lg border border-blue-100 px-3 py-2 text-xs font-semibold text-blue-700 transition hover:bg-blue-50 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500"><MessageCircle size={14} />Ask about this lecture</Link>
                </div>
              </article>
            ))}
          </div>
        )}
        <p className="mt-3 text-xs leading-5 text-slate-400">The backend does not yet provide a document-list or delete endpoint. This list is kept in memory for the current session.</p>
      </section>
    </div>
  );
}

export default Documents;
