export interface DocumentMetadata {
  title: string | null;
  author: string | null;
  subject: string | null;
  keywords: string | null;
  creator: string | null;
  producer: string | null;
  creation_date: string | null;
  modification_date: string | null;
  page_count: number;
  file_size_bytes: number;
}

export interface UploadedDocument {
  document_id: string;
  filename: string;
  total_pages: number;
  pages: Array<{ page_number: number; text: string }>;
  metadata: DocumentMetadata;
  total_chunks: number;
  ingestion_status: string;
}

export interface SessionDocument {
  document_id: string;
  filename: string;
  total_pages: number;
  metadata: DocumentMetadata;
  total_chunks: number;
  ingestion_status: string;
  uploaded_at: string;
}

export interface QuestionRequest {
  question: string;
  document_id?: string;
  n_results: number;
}

export interface SourceReference {
  document_id: string;
  chunk_id: string;
  page_numbers: number[];
}

export interface QuestionResponse {
  answer: string;
  sources: SourceReference[];
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  sources?: SourceReference[];
}
