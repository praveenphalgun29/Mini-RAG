"use client";

import { useState, useRef, useEffect } from "react";

interface Message {
  role: "user" | "assistant" | "loading";
  content: string;
}

interface ChatSectionProps {
  sessionId: string;
  fileName: string;
  onReset: () => void;
}

export default function ChatSection({ sessionId, fileName, onReset }: ChatSectionProps) {
  const [messages, setMessages] = useState<Message[]>([
    {
      role: "assistant",
      content: `Hi! I've indexed "${fileName}". Ask me anything about it!`,
    },
  ]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const sendMessage = async () => {
    if (!input.trim() || isLoading) return;

    const userQuestion = input.trim();
    setInput("");

    setMessages((prev) => [...prev, { role: "user", content: userQuestion }]);
    setMessages((prev) => [...prev, { role: "loading", content: "Thinking..." }]);
    setIsLoading(true);

    try {
      const res = await fetch("http://localhost:8000/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          session_id: sessionId,
          question: userQuestion,
        }),
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.detail || "Chat failed");
      }

      setMessages((prev) => [
        ...prev.filter((m) => m.role !== "loading"),
        { role: "assistant", content: data.answer },
      ]);

    } catch (err: any) {
      setMessages((prev) => [
        ...prev.filter((m) => m.role !== "loading"),
        { role: "assistant", content: `Error: ${err.message}` },
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  return (
    <div className="chat-card">
      <div className="chat-header">
        <h2> Chat with your document</h2>
        <button className="btn btn-secondary" onClick={onReset}>
          New Document
        </button>
      </div>

      <div className="chat-messages">
        {messages.map((msg, idx) => (
          <div
            key={idx}
            className={`message ${
              msg.role === "user"
                ? "message-user"
                : msg.role === "loading"
                ? "message-loading"
                : "message-assistant"
            }`}
          >
            {msg.content}
          </div>
        ))}
        <div ref={bottomRef} />
      </div>

      <div className="chat-input-area">
        <input
          type="text"
          className="chat-input"
          placeholder="Ask a question about your document..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={isLoading}
        />
        <button
          className="btn-send"
          onClick={sendMessage}
          disabled={isLoading || !input.trim()}
        >
          Send
        </button>
      </div>
    </div>
  );
}
