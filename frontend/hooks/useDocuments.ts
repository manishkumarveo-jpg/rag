"use client";

import { useCallback, useEffect, useState } from "react";
import { deleteDocument, listDocuments, uploadDocuments } from "@/lib/api";
import type { DocumentInfo } from "@/types";

/** Owns the uploaded-document list: initial fetch, upload with progress, and delete. */
export function useDocuments() {
  const [documents, setDocuments] = useState<DocumentInfo[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);

  const refresh = useCallback(async () => {
    try {
      setDocuments(await listDocuments());
    } catch {
      // surfaced via the sidebar's empty/offline state, nothing to throw here
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  const upload = useCallback(
    async (files: File[]) => {
      setUploading(true);
      setProgress(0);
      try {
        await uploadDocuments(files, setProgress);
      } finally {
        setUploading(false);
        setProgress(0);
        await refresh();
      }
    },
    [refresh],
  );

  const remove = useCallback(
    async (id: string) => {
      setDocuments((prev) => prev.filter((d) => d.id !== id));
      try {
        await deleteDocument(id);
      } finally {
        await refresh();
      }
    },
    [refresh],
  );

  return { documents, loading, uploading, progress, upload, remove };
}
