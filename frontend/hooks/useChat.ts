"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { sendMessage } from "@/lib/api";
import type { ChatMessage } from "@/types";

const STORAGE_KEY = "rag-chat-history";

function makeId(): string {
  return crypto.randomUUID();
}

/** Owns the conversation: sending, streaming updates, retry, and persistence
 * within the browser session (sessionStorage — no backend chat storage). */
export function useChat(topK: number) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [isWaiting, setIsWaiting] = useState(false); // waiting for the first token
  const [isStreaming, setIsStreaming] = useState(false); // request in flight
  const abortRef = useRef<AbortController | null>(null);

  useEffect(() => {
    const saved = sessionStorage.getItem(STORAGE_KEY);
    if (saved) setMessages(JSON.parse(saved));
  }, []);

  useEffect(() => {
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(messages));
  }, [messages]);

  const ask = useCallback(
    async (text: string) => {
      const userMessage: ChatMessage = { id: makeId(), role: "user", content: text, createdAt: Date.now() };
      const assistantId = makeId();

      setMessages((prev) => [
        ...prev,
        userMessage,
        { id: assistantId, role: "assistant", content: "", createdAt: Date.now() },
      ]);
      setIsWaiting(true);
      setIsStreaming(true);

      const controller = new AbortController();
      abortRef.current = controller;

      await sendMessage(
        text,
        {
          onToken: (token) => {
            setIsWaiting(false);
            setMessages((prev) =>
              prev.map((m) => (m.id === assistantId ? { ...m, content: m.content + token } : m)),
            );
          },
          onDone: (sources) => {
            setMessages((prev) => prev.map((m) => (m.id === assistantId ? { ...m, sources } : m)));
            setIsStreaming(false);
            setIsWaiting(false);
          },
          onError: (message) => {
            setMessages((prev) =>
              prev.map((m) => (m.id === assistantId ? { ...m, content: message, isError: true } : m)),
            );
            setIsStreaming(false);
            setIsWaiting(false);
          },
        },
        controller.signal,
        topK,
      );
    },
    [topK],
  );

  const send = useCallback(() => {
    const text = input.trim();
    if (!text) return;
    setInput("");
    void ask(text);
  }, [input, ask]);

  const stop = useCallback(() => {
    abortRef.current?.abort();
    setIsStreaming(false);
    setIsWaiting(false);
  }, []);

  const retryLast = useCallback(() => {
    const lastUser = [...messages].reverse().find((m) => m.role === "user");
    if (lastUser) void ask(lastUser.content);
  }, [messages, ask]);

  const clear = useCallback(() => {
    setMessages([]);
    sessionStorage.removeItem(STORAGE_KEY);
  }, []);

  return { messages, input, setInput, send, stop, clear, retryLast, isStreaming, isWaiting };
}
