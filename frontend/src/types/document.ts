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
  metadata: DocumentMetadata;
  total_chunks: number;
  ingestion_status: string;
}

export interface DocumentListItem {
  document_id: string;
  filename: string;
  title: string | null;
  total_pages: number;
  total_chunks: number;
  ingestion_status: string;
  created_at: string;
  file_size_bytes: number | null;
  has_file: boolean;
}

export interface DocumentListResponse {
  document_id: string;
  filename: string;
  title: string | null;
  total_pages: number;
  total_chunks: number;
  ingestion_status: string;
  created_at: string;
  has_file: boolean;
}

export interface DocumentDownloadUrl {
  url: string;
  expires_at: string;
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

export interface Conversation {
  conversation_id: string;
  title: string;
  document_id: string | null;
  created_at: string;
  updated_at: string;
}

export interface ConversationMessage {
  message_id: string;
  conversation_id: string;
  role: "user" | "assistant";
  content: string;
  created_at: string;
}

export interface CreateConversationRequest {
  title?: string;
  document_id?: string | null;
}

export interface SendConversationMessageResponse {
  conversation_id: string;
  user_message: ConversationMessage;
  assistant_message: ConversationMessage;
  sources: SourceReference[];
}
