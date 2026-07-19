"use client";

import { useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { ChevronDown, FileText } from "lucide-react";
import type { SourceCitation } from "@/types";
import { cn } from "@/lib/utils";

/** Collapsible list of retrieved chunks behind an assistant answer: document
 * name, page, chunk index, retrieved text, and similarity score for each. */
export function SourceCitations({ sources }: { sources: SourceCitation[] }) {
  const [open, setOpen] = useState(false);
  if (sources.length === 0) return null;

  return (
    <div className="mt-3 border-t border-white/10 pt-2">
      <button
        onClick={() => setOpen((o) => !o)}
        className="flex items-center gap-1.5 text-xs font-medium text-zinc-400 hover:text-zinc-200"
      >
        <FileText className="h-3.5 w-3.5" />
        {sources.length} source{sources.length > 1 ? "s" : ""}
        <ChevronDown className={cn("h-3.5 w-3.5 transition-transform", open && "rotate-180")} />
      </button>
      <AnimatePresence initial={false}>
        {open && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            className="mt-2 space-y-2 overflow-hidden"
          >
            {sources.map((s, i) => (
              <div key={i} className="rounded-lg border border-white/10 bg-white/5 p-2.5 text-xs">
                <div className="flex items-center justify-between gap-2 text-zinc-300">
                  <span className="font-medium">
                    {s.document_name} · page {s.page} · chunk {s.chunk_index}
                  </span>
                  <span className="shrink-0 text-emerald-400">{(s.similarity_score * 100).toFixed(1)}%</span>
                </div>
                <p className="mt-1 line-clamp-3 text-zinc-400">{s.text}</p>
              </div>
            ))}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
