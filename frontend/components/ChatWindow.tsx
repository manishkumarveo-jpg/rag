"use client";

import { useEffect, useRef } from "react";
import { Sparkles } from "lucide-react";
import { ChatInput } from "@/components/ChatInput";
import { ChatMessage } from "@/components/ChatMessage";
import { TypingIndicator } from "@/components/TypingIndicator";
import type { ChatMessage as ChatMessageType } from "@/types";

interface ChatWindowProps {
  messages: ChatMessageType[];
  input: string;
  setInput: (value: string) => void;
  send: () => void;
  stop: () => void;
  retryLast: () => void;
  isStreaming: boolean;
  isWaiting: boolean;
  hasDocuments: boolean;
}

export function ChatWindow({
  messages,
  input,
  setInput,
  send,
  stop,
  retryLast,
  isStreaming,
  isWaiting,
  hasDocuments,
}: ChatWindowProps) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isWaiting]);

  return (
    <div className="flex h-full flex-1 flex-col">
      <div className="flex-1 overflow-y-auto">
        {messages.length === 0 ? (
          <div className="flex h-full flex-col items-center justify-center gap-3 px-6 text-center text-zinc-400">
            <Sparkles className="h-10 w-10 text-emerald-500" />
            <p className="text-lg font-medium text-zinc-200">Ask anything about your documents</p>
            <p className="max-w-sm text-sm">
              {hasDocuments
                ? "Your documents are indexed and ready. Ask a question to get started."
                : "Upload a document from the sidebar first, then ask a question."}
            </p>
          </div>
        ) : (
          <div className="mx-auto max-w-3xl pb-4">
            {messages.map((m) => (
              <ChatMessage key={m.id} message={m} onRetry={m.isError ? retryLast : undefined} />
            ))}
            {isWaiting && <TypingIndicator />}
          </div>
        )}
        <div ref={bottomRef} />
      </div>
      <ChatInput value={input} onChange={setInput} onSend={send} onStop={stop} isStreaming={isStreaming} disabled={isWaiting} />
    </div>
  );
}
