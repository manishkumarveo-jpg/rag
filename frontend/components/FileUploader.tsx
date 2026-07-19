"use client";

import { useCallback, useRef, useState, type DragEvent } from "react";
import { UploadCloud } from "lucide-react";
import { Loading } from "@/components/Loading";
import { cn } from "@/lib/utils";

const ACCEPTED = [".pdf", ".docx", ".txt", ".md"];
const MAX_SIZE_MB = 20;

interface FileUploaderProps {
  onUpload: (files: File[]) => void;
  uploading: boolean;
  progress: number;
}

export function FileUploader({ onUpload, uploading, progress }: FileUploaderProps) {
  const [isDragging, setIsDragging] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const validate = (files: File[]): File[] => {
    const valid: File[] = [];
    for (const file of files) {
      const ext = "." + (file.name.split(".").pop() ?? "").toLowerCase();
      if (!ACCEPTED.includes(ext)) {
        setError(`Unsupported file type: ${file.name}`);
        continue;
      }
      if (file.size === 0) {
        setError(`${file.name} is empty`);
        continue;
      }
      if (file.size > MAX_SIZE_MB * 1024 * 1024) {
        setError(`${file.name} exceeds ${MAX_SIZE_MB}MB`);
        continue;
      }
      valid.push(file);
    }
    return valid;
  };

  const handleFiles = useCallback(
    (files: FileList | null) => {
      if (!files || files.length === 0) return;
      setError(null);
      const valid = validate(files.length ? Array.from(files) : []);
      if (valid.length > 0) onUpload(valid);
    },
    [onUpload],
  );

  const onDrop = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setIsDragging(false);
    handleFiles(e.dataTransfer.files);
  };

  return (
    <div className="space-y-2">
      <div
        onDragOver={(e) => {
          e.preventDefault();
          setIsDragging(true);
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={onDrop}
        onClick={() => inputRef.current?.click()}
        className={cn(
          "flex cursor-pointer flex-col items-center justify-center gap-2 rounded-xl border-2 border-dashed p-6 text-center transition-colors",
          isDragging ? "border-emerald-500 bg-emerald-500/10" : "border-white/15 hover:border-white/30",
        )}
      >
        <UploadCloud className="h-6 w-6 text-zinc-400" />
        <p className="text-sm text-zinc-300">Drag & drop files, or click to browse</p>
        <p className="text-xs text-zinc-500">PDF, DOCX, TXT, MD · up to {MAX_SIZE_MB}MB</p>
        <input
          ref={inputRef}
          type="file"
          multiple
          accept={ACCEPTED.join(",")}
          className="hidden"
          onChange={(e) => {
            handleFiles(e.target.files);
            e.target.value = "";
          }}
        />
      </div>
      {uploading && progress < 100 && (
        <div className="h-1.5 w-full overflow-hidden rounded-full bg-white/10">
          <div className="h-full bg-emerald-500 transition-all" style={{ width: `${progress}%` }} />
        </div>
      )}
      {uploading && progress >= 100 && (
        <Loading label="Processing & indexing document(s)... this can take a bit longer on a cold backend." />
      )}
      {error && <p className="text-xs text-red-400">{error}</p>}
    </div>
  );
}
