"use client";

import { AlertCircle, FileText, Loader2, Trash2 } from "lucide-react";
import type { DocumentInfo } from "@/types";
import { Badge } from "@/components/ui/badge";

export function DocumentCard({ doc, onDelete }: { doc: DocumentInfo; onDelete: (id: string) => void }) {
  return (
    <div className="group flex items-start gap-2 rounded-lg border border-white/10 bg-white/5 p-3">
      <FileText className="mt-0.5 h-4 w-4 shrink-0 text-zinc-400" />
      <div className="min-w-0 flex-1">
        <p className="truncate text-sm font-medium text-zinc-200" title={doc.filename}>
          {doc.filename}
        </p>
        <div className="mt-1 flex flex-wrap items-center gap-2">
          {doc.status === "ready" && <Badge variant="success">Ready</Badge>}
          {doc.status === "processing" && (
            <Badge variant="pending">
              <Loader2 className="mr-1 h-3 w-3 animate-spin" />
              Processing
            </Badge>
          )}
          {doc.status === "failed" && (
            <Badge variant="error">
              <AlertCircle className="mr-1 h-3 w-3" />
              Failed
            </Badge>
          )}
          {doc.status === "ready" && (
            <span className="text-xs text-zinc-500">
              {doc.chunk_count} chunks · {doc.word_count} words
            </span>
          )}
        </div>
        {doc.error && <p className="mt-1 text-xs text-red-400">{doc.error}</p>}
      </div>
      <button
        onClick={() => onDelete(doc.id)}
        className="rounded p-1 text-zinc-500 opacity-0 transition-opacity hover:text-red-400 group-hover:opacity-100"
        aria-label={`Delete ${doc.filename}`}
      >
        <Trash2 className="h-4 w-4" />
      </button>
    </div>
  );
}
