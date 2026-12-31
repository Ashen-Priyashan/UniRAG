import { useEffect, useRef, useState } from "react";
import type { FormEvent, KeyboardEvent } from "react";
import { Link, useLocation } from "react-router-dom";
import {
  AlertCircle,
  ArrowUp,
  BookOpen,
  FileText,
  LoaderCircle,
  MessageCircle,
  Plus,
  Sparkles,
  Trash2,
} from "lucide-react";

import FormattedAnswer from "../components/ui/FormattedAnswer";
import { useAppData } from "../hooks/useAppData";
import {
  createConversation,
  deleteConversation,
  getApiErrorMessage,
  getConversationMessages,
  getConversations,
  sendConversationMessage,
} from "../services/api";
import type { ChatMessage, Conversation, ConversationMessage, SourceReference } from "../types/document";

const suggestions = [
  "Summarize the main ideas in my lecture",
  "Explain a difficult concept in simpler terms",
  "What are the key points I should remember?",
];

function groupSources(sources: SourceReference[], documents: Array<{ document_id: string; filename: string }>) {
  const grouped = new Map<string, { documentId: string; filename?: string; pages: Set<number> }>();

  for (const source of sources) {
    const group = grouped.get(source.document_id) ?? {
      documentId: source.document_id,
      filename: documents.find((document) => document.document_id === source.document_id)?.filename,
      pages: new Set<number>(),
    };
    source.page_numbers.forEach((page) => group.pages.add(page));
    grouped.set(source.document_id, group);
  }

  return [...grouped.values()].map((group) => ({
    ...group,
    pages: [...group.pages].sort((left, right) => left - right),
  }));
}

function toChatMessage(message: ConversationMessage): ChatMessage {
  return {
    id: message.message_id,
    role: message.role,
    content: message.content,
  };
}

function Assistant() {
  const { documents, recordQuestion } = useAppData();
  const location = useLocation();
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [selectedConversationId, setSelectedConversationId] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [question, setQuestion] = useState("");
  const [selectedDocumentId, setSelectedDocumentId] = useState(() => {
    return (location.state as { documentId?: string } | null)?.documentId ?? "";
  });
  const [isLoadingConversations, setIsLoadingConversations] = useState(true);
  const [isLoadingMessages, setIsLoadingMessages] = useState(false);
  const [isSending, setIsSending] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);
  const [error, setError] = useState("");
  const conversationEndRef = useRef<HTMLDivElement>(null);
  const questionInputRef = useRef<HTMLTextAreaElement>(null);
  const messageLoadIdRef = useRef(0);

  useEffect(() => {
    let cancelled = false;

    const loadConversations = async () => {
      try {
        const result = await getConversations();
        if (cancelled) return;
        setConversations(result);
        if (result.length > 0) {
          setSelectedConversationId(result[0].conversation_id);
          setSelectedDocumentId(result[0].document_id ?? "");
        }
      } catch (requestError: unknown) {
        if (!cancelled) {
          setError(getApiErrorMessage(requestError, "Could not load saved conversations."));
        }
      } finally {
        if (!cancelled) setIsLoadingConversations(false);
      }
    };

    void loadConversations();
    return () => {
      cancelled = true;
    };
  }, []);

  useEffect(() => {
    if (!selectedConversationId) return;

    const requestId = ++messageLoadIdRef.current;

    void getConversationMessages(selectedConversationId)
      .then((result) => {
        if (requestId === messageLoadIdRef.current) setMessages(result.map(toChatMessage));
      })
      .catch((requestError: unknown) => {
        if (requestId === messageLoadIdRef.current) {
          setError(getApiErrorMessage(requestError, "Could not load this conversation."));
        }
      })
      .finally(() => {
        if (requestId === messageLoadIdRef.current) setIsLoadingMessages(false);
      });
  }, [selectedConversationId]);

  useEffect(() => {
    conversationEndRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages, isSending]);

  const selectedConversation = conversations.find(
    (conversation) => conversation.conversation_id === selectedConversationId,
  );
  const selectedDocument = documents.find((document) => document.document_id === selectedDocumentId);

  const openConversation = (conversation: Conversation) => {
    setError("");
    setIsLoadingMessages(true);
    setSelectedDocumentId(conversation.document_id ?? "");
    setSelectedConversationId(conversation.conversation_id);
  };

  const startNewConversation = () => {
    if (isSending || isDeleting) return;
    setError("");
    messageLoadIdRef.current += 1;
    setIsLoadingMessages(false);
    setSelectedConversationId("");
    setMessages([]);
    questionInputRef.current?.focus();
  };

  const removeConversation = async () => {
    if (!selectedConversation || isDeleting) return;
    setError("");
    setIsDeleting(true);

    try {
      await deleteConversation(selectedConversation.conversation_id);
      messageLoadIdRef.current += 1;
      setIsLoadingMessages(false);
      const remaining = conversations.filter(
        (conversation) => conversation.conversation_id !== selectedConversation.conversation_id,
      );
      setConversations(remaining);
      setMessages([]);
      setSelectedConversationId(remaining[0]?.conversation_id ?? "");
      setSelectedDocumentId(remaining[0]?.document_id ?? "");
    } catch (requestError: unknown) {
      setError(getApiErrorMessage(requestError, "Could not delete this conversation."));
    } finally {
      setIsDeleting(false);
    }
  };

  const sendQuestion = async (value = question) => {
    const trimmedQuestion = value.trim();
    if (!trimmedQuestion || isSending || isLoadingMessages) return;

    setQuestion("");
    setError("");
    setIsSending(true);
    const optimisticId = crypto.randomUUID();
    setMessages((current) => [...current, { id: optimisticId, role: "user", content: trimmedQuestion }]);

    let conversationId = selectedConversationId;
    try {
      if (!conversationId) {
        const conversation = await createConversation({
          title: "New conversation",
          document_id: selectedDocumentId || null,
        });
        conversationId = conversation.conversation_id;
        setConversations((current) => [conversation, ...current]);
      }

      const response = await sendConversationMessage(conversationId, trimmedQuestion);
      setMessages((current) => [
        ...current.filter((message) => message.id !== optimisticId),
        toChatMessage(response.user_message),
        { ...toChatMessage(response.assistant_message), sources: response.sources },
      ]);
      setConversations((current) => current.map((conversation) => (
        conversation.conversation_id === conversationId && conversation.title === "New conversation"
          ? { ...conversation, title: trimmedQuestion.slice(0, 255), updated_at: new Date().toISOString() }
          : conversation.conversation_id === conversationId
            ? { ...conversation, updated_at: new Date().toISOString() }
            : conversation
      )));
      setSelectedConversationId(conversationId);
      recordQuestion();
    } catch (requestError: unknown) {
      setMessages((current) => current.filter((message) => message.id !== optimisticId));
      if (conversationId) {
        if (conversationId !== selectedConversationId) {
          setIsLoadingMessages(true);
          setSelectedConversationId(conversationId);
        } else {
          try {
            const savedMessages = await getConversationMessages(conversationId);
            setMessages(savedMessages.map(toChatMessage));
          } catch {
            // Keep the original request error for the user.
          }
        }
      }
      setError(getApiErrorMessage(requestError, "Could not send your message."));
    } finally {
      setIsSending(false);
      questionInputRef.current?.focus();
    }
  };

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    void sendQuestion();
  };

  const handleKeyDown = (event: KeyboardEvent<HTMLTextAreaElement>) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      void sendQuestion();
    }
  };

  const documentUnavailable = selectedDocumentId && !selectedDocument;

  return (
    <div className="mx-auto flex min-h-[calc(100dvh-150px)] max-w-5xl flex-col">
      <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
        <div className="flex min-w-0 items-center gap-3">
          <div className="flex size-10 shrink-0 items-center justify-center rounded-xl bg-blue-600 text-white shadow-sm shadow-blue-200"><Sparkles size={19} /></div>
          <div className="min-w-0"><h2 className="font-semibold text-slate-950">Study conversation</h2><p className="truncate text-xs text-slate-500">Answers are grounded in retrieved lecture passages</p></div>
        </div>
        <div className="flex items-center gap-2">
          {selectedConversation && (
            <button type="button" onClick={() => void removeConversation()} disabled={isDeleting || isSending} aria-label="Delete conversation" className="inline-flex items-center gap-2 rounded-lg border border-red-200 bg-white px-3 py-2 text-xs font-semibold text-red-700 transition hover:bg-red-50 disabled:opacity-50">
              <Trash2 size={14} />{isDeleting ? "Deleting…" : "Delete"}
            </button>
          )}
          <button type="button" onClick={startNewConversation} disabled={isSending || isDeleting} className="inline-flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-600 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-40"><Plus size={15} />New conversation</button>
        </div>
      </div>

      <section className="flex min-h-[430px] flex-1 flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 px-4 py-3 sm:px-5">
          <label htmlFor="conversation-select" className="flex min-w-0 items-center gap-2 text-sm font-medium text-slate-700"><MessageCircle size={16} className="shrink-0 text-blue-600" />Conversation</label>
          <select id="conversation-select" value={selectedConversationId} onChange={(event) => {
            const conversation = conversations.find((item) => item.conversation_id === event.target.value);
            if (conversation) openConversation(conversation);
            else startNewConversation();
          }} aria-label="Choose a saved conversation" className="max-w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs font-medium text-slate-700 outline-none focus:border-blue-400 focus:ring-2 focus:ring-blue-100 sm:max-w-[340px]">
            <option value="">{isLoadingConversations ? "Loading conversations…" : "Start a new conversation"}</option>
            {conversations.map((conversation) => <option key={conversation.conversation_id} value={conversation.conversation_id}>{conversation.title}</option>)}
          </select>
          <label htmlFor="document-scope" className="flex min-w-0 items-center gap-2 text-sm font-medium text-slate-700"><BookOpen size={16} className="shrink-0 text-blue-600" />Search scope</label>
          <select id="document-scope" value={selectedDocumentId} disabled={Boolean(selectedConversationId)} onChange={(event) => setSelectedDocumentId(event.target.value)} aria-label="Choose lecture material for a new conversation" className="max-w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs font-medium text-slate-700 outline-none focus:border-blue-400 focus:ring-2 focus:ring-blue-100 disabled:bg-slate-50 sm:max-w-[340px]">
            <option value="">All indexed documents</option>
            {documents.map((document) => <option key={document.document_id} value={document.document_id}>{document.filename}</option>)}
            {documentUnavailable && <option value={selectedDocumentId}>Linked document ({selectedDocumentId.slice(0, 8)})</option>}
          </select>
        </div>

        <div className="flex-1 px-4 py-5 sm:px-6 sm:py-7">
          {isLoadingMessages ? (
            <div className="flex min-h-[300px] items-center justify-center gap-2 text-sm text-slate-500"><LoaderCircle size={16} className="animate-spin" />Loading conversation…</div>
          ) : messages.length === 0 ? (
            <div className="mx-auto flex min-h-[310px] max-w-xl flex-col items-center justify-center text-center">
              <div className="flex size-12 items-center justify-center rounded-2xl border border-blue-100 bg-blue-50 text-blue-700"><MessageCircle size={22} /></div>
              <h3 className="mt-4 text-lg font-semibold tracking-tight text-slate-950">What are you studying today?</h3>
              <p className="mt-2 max-w-md text-sm leading-6 text-slate-500">Ask a question and UniRAG will search indexed lecture material, then show where its answer came from.</p>
              {documents.length === 0 && (
                <div className="mt-5 max-w-lg rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-left">
                  <p className="text-sm font-semibold text-amber-950">No documents uploaded in this browser session</p>
                  <p className="mt-1 text-xs leading-5 text-amber-900">With all indexed documents selected, the backend can still search lecture chunks already stored in ChromaDB. This page cannot list those documents or show their filenames until you upload them in this session.</p>
                  <Link to="/documents" className="mt-3 inline-flex items-center gap-2 text-sm font-semibold text-amber-950 underline decoration-amber-400 underline-offset-4"><FileText size={15} />Upload a lecture PDF</Link>
                </div>
              )}
              <div className="mt-5 flex w-full flex-col gap-2 text-left">
                {suggestions.map((suggestion) => <button key={suggestion} type="button" onClick={() => { setQuestion(suggestion); questionInputRef.current?.focus(); }} className="rounded-xl border border-slate-200 px-3.5 py-3 text-sm text-slate-600 transition hover:border-blue-200 hover:bg-blue-50/50 hover:text-blue-800 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500">{suggestion}</button>)}
              </div>
            </div>
          ) : (
            <div className="mx-auto max-w-3xl space-y-6">
              {messages.map((message) => (
                <article key={message.id} className={`flex gap-3 ${message.role === "user" ? "justify-end" : "justify-start"}`}>
                  {message.role === "assistant" && <div className="mt-0.5 flex size-8 shrink-0 items-center justify-center rounded-lg bg-blue-50 text-blue-700"><Sparkles size={16} /></div>}
                  <div className={`max-w-[88%] min-w-0 rounded-2xl px-4 py-3 sm:max-w-[80%] ${message.role === "user" ? "rounded-br-md bg-blue-600 text-white" : "rounded-bl-md border border-slate-200 bg-slate-50 text-slate-800"}`}>
                    <FormattedAnswer text={message.content} variant={message.role} />
                    {message.sources && message.sources.length > 0 && (
                      <div className="mt-4 border-t border-slate-200/80 pt-3">
                        <details className="group rounded-lg border border-slate-200 bg-white">
                          <summary className="cursor-pointer list-none rounded-lg px-3 py-2.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500">Sources · {message.sources.length} {message.sources.length === 1 ? "passage" : "passages"}</summary>
                          <div className="space-y-2 border-t border-slate-100 p-2.5">
                            {groupSources(message.sources, documents).map((source) => (
                              <div key={source.documentId} className="rounded-md bg-slate-50 px-3 py-2 text-xs text-slate-600">
                                {source.filename && <p className="mb-1 flex items-start gap-1.5 font-medium text-slate-800"><FileText size={13} className="mt-0.5 shrink-0 text-blue-600" /><span className="break-words">{source.filename}</span></p>}
                                <p className="break-all"><span className="font-medium text-slate-700">Document ID:</span> {source.documentId}</p>
                                <p className="mt-1">{source.pages.length ? `Pages ${source.pages.join(", ")}` : "Page numbers not provided"}</p>
                              </div>
                            ))}
                          </div>
                        </details>
                      </div>
                    )}
                  </div>
                  {message.role === "user" && <div className="mt-0.5 flex size-8 shrink-0 items-center justify-center rounded-full bg-slate-100 text-xs font-semibold text-slate-600">U</div>}
                </article>
              ))}
              {isSending && <div className="flex items-center gap-3 text-sm text-slate-500"><div className="flex size-8 items-center justify-center rounded-lg bg-blue-50 text-blue-700"><Sparkles size={16} /></div><div className="flex items-center gap-2 rounded-2xl rounded-bl-md border border-slate-200 bg-slate-50 px-4 py-3"><LoaderCircle size={15} className="animate-spin" />Searching your lectures and drafting an answer…</div></div>}
              <div ref={conversationEndRef} />
            </div>
          )}
          {error && <p role="alert" className="mx-auto mt-4 flex max-w-3xl items-start gap-2 rounded-xl border border-red-100 bg-red-50 p-3 text-sm text-red-700"><AlertCircle size={17} className="mt-0.5 shrink-0" />{error}</p>}
        </div>

        <div className="border-t border-slate-100 bg-white p-3 sm:p-4">
          {selectedDocument && <p className="mb-2 truncate px-1 text-xs text-slate-500">Searching in <span className="font-medium text-slate-700">{selectedDocument.filename}</span></p>}
          <form onSubmit={handleSubmit} className="mx-auto flex max-w-3xl items-end gap-2 rounded-2xl border border-slate-200 bg-slate-50 p-2 transition focus-within:border-blue-300 focus-within:ring-2 focus-within:ring-blue-50">
            <textarea ref={questionInputRef} value={question} onChange={(event) => setQuestion(event.target.value)} onKeyDown={handleKeyDown} rows={1} maxLength={4000} placeholder="Ask about a concept, method, or lecture…" aria-label="Your question" disabled={isLoadingConversations || isLoadingMessages || isSending} className="max-h-36 min-h-10 flex-1 resize-y bg-transparent px-2 py-2 text-sm leading-5 text-slate-800 outline-none placeholder:text-slate-400 disabled:opacity-60" />
            <span className="hidden self-center px-1 text-[10px] text-slate-400 sm:block">Enter to send · Shift+Enter for a new line</span>
            <button type="submit" disabled={!question.trim() || isLoadingConversations || isLoadingMessages || isSending} aria-label="Send question" className="flex size-10 shrink-0 items-center justify-center rounded-xl bg-blue-600 text-white transition hover:bg-blue-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:bg-slate-300"><ArrowUp size={18} /></button>
          </form>
          <p className="mx-auto mt-2 max-w-3xl px-1 text-[11px] text-slate-400">Answers use retrieved lecture context. Check the source pages when accuracy matters.</p>
        </div>
      </section>
    </div>
  );
}

export default Assistant;
