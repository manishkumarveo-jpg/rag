"use client";

import { useState } from "react";
import { ChatWindow } from "@/components/ChatWindow";
import { Sidebar } from "@/components/Sidebar";
import { useChat } from "@/hooks/useChat";
import { useDocuments } from "@/hooks/useDocuments";

export default function Home() {
  const [topK, setTopK] = useState(5);
  const docs = useDocuments();
  const chat = useChat(topK);

  return (
    <main className="flex h-screen overflow-hidden bg-zinc-950">
      <Sidebar
        documents={docs.documents}
        loading={docs.loading}
        uploading={docs.uploading}
        progress={docs.progress}
        onUpload={docs.upload}
        onDelete={docs.remove}
        onNewConversation={chat.clear}
        topK={topK}
        onTopKChange={setTopK}
      />
      <ChatWindow
        messages={chat.messages}
        input={chat.input}
        setInput={chat.setInput}
        send={chat.send}
        stop={chat.stop}
        retryLast={chat.retryLast}
        isStreaming={chat.isStreaming}
        isWaiting={chat.isWaiting}
        hasDocuments={docs.documents.some((d) => d.status === "ready")}
      />
    </main>
  );
}
