export type ChatRole = "user" | "assistant";

export interface SourceCitation {
  document_name: string;
  document_id: string;
  page: number;
  chunk_index: number;
  text: string;
  similarity_score: number;
}

export interface ChatMessage {
  id: string;
  role: ChatRole;
  content: string;
  sources?: SourceCitation[];
  createdAt: number;
  isError?: boolean;
}

export type DocumentStatus = "processing" | "ready" | "failed";

export interface DocumentInfo {
  id: string;
  filename: string;
  status: DocumentStatus;
  chunk_count: number;
  word_count: number;
  uploaded_at: string;
  error?: string | null;
}

export interface UploadResult {
  id: string;
  filename: string;
  status: DocumentStatus;
  chunk_count: number;
  word_count: number;
  error?: string | null;
}

export interface HealthStatus {
  status: string;
  groq_configured: boolean;
  documents_indexed: number;
}

export type StreamEvent =
  | { type: "token"; content: string }
  | { type: "done"; sources: SourceCitation[] }
  | { type: "error"; message: string };
