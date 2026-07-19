/**
 * Reusable API client for the FastAPI backend. Every network call the app
 * makes goes through one of these functions — components never call fetch
 * directly.
 */
import type { DocumentInfo, HealthStatus, SourceCitation, StreamEvent, UploadResult } from "@/types";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export async function healthCheck(): Promise<HealthStatus> {
  const res = await fetch(`${API_BASE_URL}/health`);
  if (!res.ok) throw new Error("Health check failed");
  return res.json();
}

export async function listDocuments(): Promise<DocumentInfo[]> {
  const res = await fetch(`${API_BASE_URL}/documents`);
  if (!res.ok) throw new Error("Failed to load documents");
  return res.json();
}

/** Upload one or more files, reporting progress via XHR (fetch has no upload-progress event). */
export function uploadDocuments(files: File[], onProgress?: (percent: number) => void): Promise<UploadResult[]> {
  return new Promise((resolve, reject) => {
    const formData = new FormData();
    files.forEach((file) => formData.append("files", file));

    const xhr = new XMLHttpRequest();
    xhr.open("POST", `${API_BASE_URL}/upload`);

    xhr.upload.onprogress = (event) => {
      if (event.lengthComputable && onProgress) {
        onProgress(Math.round((event.loaded / event.total) * 100));
      }
    };
    xhr.onload = () => {
      if (xhr.status >= 200 && xhr.status < 300) {
        resolve(JSON.parse(xhr.responseText).results as UploadResult[]);
      } else {
        reject(new Error(`Upload failed with status ${xhr.status}`));
      }
    };
    xhr.onerror = () => reject(new Error("Network error during upload."));
    xhr.send(formData);
  });
}

export async function deleteDocument(id: string): Promise<void> {
  const res = await fetch(`${API_BASE_URL}/documents/${id}`, { method: "DELETE" });
  if (!res.ok) throw new Error("Failed to delete document");
}

interface SendMessageHandlers {
  onToken: (token: string) => void;
  onDone: (sources: SourceCitation[]) => void;
  onError: (message: string) => void;
}

/** Stream a chat answer over Server-Sent Events, invoking handlers as events arrive. */
export async function sendMessage(
  message: string,
  handlers: SendMessageHandlers,
  signal?: AbortSignal,
  topK?: number,
): Promise<void> {
  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}/chat/stream`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, top_k: topK }),
      signal,
    });
  } catch {
    handlers.onError("Could not reach the server. Is the backend running?");
    return;
  }

  if (!response.ok || !response.body) {
    handlers.onError(`Request failed with status ${response.status}`);
    return;
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  try {
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });

      const lines = buffer.split("\n\n");
      buffer = lines.pop() ?? "";

      for (const line of lines) {
        if (!line.startsWith("data: ")) continue;
        const event = JSON.parse(line.slice(6)) as StreamEvent;
        if (event.type === "token") handlers.onToken(event.content);
        else if (event.type === "done") handlers.onDone(event.sources);
        else if (event.type === "error") handlers.onError(event.message);
      }
    }
  } catch (err) {
    if ((err as Error).name !== "AbortError") {
      handlers.onError("Connection interrupted.");
    }
  }
}
