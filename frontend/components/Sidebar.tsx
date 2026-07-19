"use client";

import { MessageSquarePlus, Settings2 } from "lucide-react";
import { DocumentCard } from "@/components/DocumentCard";
import { FileUploader } from "@/components/FileUploader";
import { Loading } from "@/components/Loading";
import { Button } from "@/components/ui/button";
import type { DocumentInfo } from "@/types";

interface SidebarProps {
  documents: DocumentInfo[];
  loading: boolean;
  uploading: boolean;
  progress: number;
  onUpload: (files: File[]) => void;
  onDelete: (id: string) => void;
  onNewConversation: () => void;
  topK: number;
  onTopKChange: (value: number) => void;
}

export function Sidebar({
  documents,
  loading,
  uploading,
  progress,
  onUpload,
  onDelete,
  onNewConversation,
  topK,
  onTopKChange,
}: SidebarProps) {
  return (
    <aside className="flex h-full w-80 shrink-0 flex-col gap-4 border-r border-white/10 bg-zinc-950/60 p-4 backdrop-blur-xl">
      <div className="flex items-center justify-between">
        <h1 className="text-lg font-semibold text-zinc-100">RAG Chatbot</h1>
        <Button variant="ghost" size="icon" onClick={onNewConversation} aria-label="New conversation">
          <MessageSquarePlus className="h-4 w-4" />
        </Button>
      </div>

      <FileUploader onUpload={onUpload} uploading={uploading} progress={progress} />

      <div className="flex-1 space-y-2 overflow-y-auto">
        <p className="text-xs font-medium uppercase tracking-wide text-zinc-500">
          Documents {documents.length > 0 && `(${documents.length})`}
        </p>
        {loading && <Loading label="Loading documents..." />}
        {!loading && documents.length === 0 && <p className="text-sm text-zinc-500">No documents uploaded yet.</p>}
        {documents.map((doc) => (
          <DocumentCard key={doc.id} doc={doc} onDelete={onDelete} />
        ))}
      </div>

      <div className="space-y-1.5 border-t border-white/10 pt-3">
        <label className="flex items-center gap-1.5 text-xs font-medium uppercase tracking-wide text-zinc-500">
          <Settings2 className="h-3.5 w-3.5" /> Retrieval settings
        </label>
        <div className="flex items-center justify-between text-sm text-zinc-300">
          <span>Top K chunks</span>
          <input
            type="number"
            min={1}
            max={20}
            value={topK}
            onChange={(e) => onTopKChange(Number(e.target.value) || 1)}
            className="w-16 rounded-md border border-white/10 bg-white/5 px-2 py-1 text-right text-sm text-zinc-100 focus:outline-none focus:ring-2 focus:ring-emerald-500/50"
          />
        </div>
      </div>
    </aside>
  );
}
