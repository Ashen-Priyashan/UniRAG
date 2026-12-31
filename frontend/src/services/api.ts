import axios from "axios";

import type {
  Conversation,
  ConversationMessage,
  CreateConversationRequest,
  DocumentListResponse,
  DocumentDownloadUrl,
  QuestionRequest,
  QuestionResponse,
  SendConversationMessageResponse,
  UploadedDocument,
} from "../types/document";
import { supabase } from "./supabase";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000/api/v1",
  timeout: 120_000,
});

api.interceptors.request.use(async (config) => {
  if (supabase) {
    const { data: { session } } = await supabase.auth.getSession();
    if (session?.access_token) {
      config.headers.Authorization = `Bearer ${session.access_token}`;
    } else {
      delete config.headers.Authorization;
    }
  }
  return config;
});

export async function uploadDocument(
  file: File,
  onProgress?: (percentage: number) => void,
): Promise<UploadedDocument> {
  const formData = new FormData();
  formData.append("file", file);

  const response = await api.post<UploadedDocument>("/documents/upload", formData, {
    onUploadProgress: (event) => {
      if (event.total) onProgress?.(Math.round((event.loaded / event.total) * 100));
    },
  });

  return response.data;
}

export async function getDocuments(): Promise<DocumentListResponse[]> {
  const response = await api.get<DocumentListResponse[]>("/documents");
  return response.data;
}

export async function deleteDocument(documentId: string): Promise<void> {
  await api.delete(`/documents/${documentId}`);
}

export async function getDocumentDownloadUrl(documentId: string): Promise<DocumentDownloadUrl> {
  const response = await api.get<DocumentDownloadUrl>(`/documents/${documentId}/download-url`);
  return response.data;
}

export async function askQuestion(request: QuestionRequest): Promise<QuestionResponse> {
  const response = await api.post<QuestionResponse>("/qa/ask", request);
  return response.data;
}

export async function createConversation(request: CreateConversationRequest = {}): Promise<Conversation> {
  const response = await api.post<Conversation>("/conversations", request);
  return response.data;
}

export async function getConversations(): Promise<Conversation[]> {
  const response = await api.get<Conversation[]>("/conversations");
  return response.data;
}

export async function getConversation(conversationId: string): Promise<Conversation> {
  const response = await api.get<Conversation>(`/conversations/${conversationId}`);
  return response.data;
}

export async function getConversationMessages(conversationId: string): Promise<ConversationMessage[]> {
  const response = await api.get<ConversationMessage[]>(`/conversations/${conversationId}/messages`);
  return response.data;
}

export async function sendConversationMessage(
  conversationId: string,
  content: string,
): Promise<SendConversationMessageResponse> {
  const response = await api.post<SendConversationMessageResponse>(
    `/conversations/${conversationId}/messages`,
    { content },
  );
  return response.data;
}

export async function deleteConversation(conversationId: string): Promise<void> {
  await api.delete(`/conversations/${conversationId}`);
}

export function getApiErrorMessage(error: unknown, fallback: string): string {
  if (axios.isAxiosError<{ detail?: string }>(error)) {
    return error.response?.data?.detail ?? fallback;
  }

  return fallback;
}

export default api;
