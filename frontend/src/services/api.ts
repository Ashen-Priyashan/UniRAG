import axios from "axios";

import type { QuestionRequest, QuestionResponse, UploadedDocument } from "../types/document";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000/api/v1",
  timeout: 120_000,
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

export async function askQuestion(request: QuestionRequest): Promise<QuestionResponse> {
  const response = await api.post<QuestionResponse>("/qa/ask", request);
  return response.data;
}

export function getApiErrorMessage(error: unknown, fallback: string): string {
  if (axios.isAxiosError<{ detail?: string }>(error)) {
    return error.response?.data?.detail ?? fallback;
  }

  return fallback;
}

export default api;
