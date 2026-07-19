"use client";

import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { Prism as SyntaxHighlighter } from "react-syntax-highlighter";
import { oneDark } from "react-syntax-highlighter/dist/esm/styles/prism";
import { Bot, Check, Copy, RotateCcw, User } from "lucide-react";
import type { ChatMessage as ChatMessageType } from "@/types";
import { SourceCitations } from "@/components/SourceCitation";
import { cn } from "@/lib/utils";

export function ChatMessage({ message, onRetry }: { message: ChatMessageType; onRetry?: () => void }) {
  const [copied, setCopied] = useState(false);
  const isUser = message.role === "user";

  const handleCopy = async () => {
    await navigator.clipboard.writeText(message.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };

  return (
    <div className={cn("group flex gap-3 px-4 py-4", isUser && "flex-row-reverse")}>
      <div
        className={cn(
          "flex h-8 w-8 shrink-0 items-center justify-center rounded-full",
          isUser ? "bg-emerald-600" : "bg-zinc-700",
        )}
      >
        {isUser ? <User className="h-4 w-4 text-white" /> : <Bot className="h-4 w-4 text-white" />}
      </div>

      <div
        className={cn(
          "relative max-w-[75%] rounded-2xl px-4 py-3 text-sm",
          isUser ? "bg-emerald-600 text-white" : "border border-white/10 bg-white/5 text-zinc-100",
          message.isError && "border-red-500/30 bg-red-500/10",
        )}
      >
        <div className="prose prose-invert prose-sm max-w-none prose-p:leading-relaxed">
          <ReactMarkdown
            remarkPlugins={[remarkGfm]}
            components={{
              code({ className, children, ...props }) {
                const match = /language-(\w+)/.exec(className || "");
                return match ? (
                  <SyntaxHighlighter style={oneDark} language={match[1]} PreTag="div">
                    {String(children).replace(/\n$/, "")}
                  </SyntaxHighlighter>
                ) : (
                  <code className={className} {...props}>
                    {children}
                  </code>
                );
              },
            }}
          >
            {message.content}
          </ReactMarkdown>
        </div>

        {!isUser && message.sources && <SourceCitations sources={message.sources} />}

        {message.isError && onRetry && (
          <button
            onClick={onRetry}
            className="mt-2 flex items-center gap-1 text-xs font-medium text-red-300 hover:text-red-200"
          >
            <RotateCcw className="h-3 w-3" /> Retry
          </button>
        )}

        {!isUser && message.content && !message.isError && (
          <button
            onClick={handleCopy}
            className="absolute -bottom-2 right-2 rounded-full bg-zinc-800 p-1.5 opacity-0 transition-opacity group-hover:opacity-100"
            aria-label="Copy message"
          >
            {copied ? <Check className="h-3 w-3 text-emerald-400" /> : <Copy className="h-3 w-3 text-zinc-400" />}
          </button>
        )}
      </div>
    </div>
  );
}
