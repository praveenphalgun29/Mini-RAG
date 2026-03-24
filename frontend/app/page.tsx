"use client";

import { useState } from "react";
import UploadSection from "@/components/UploadSection";
import ChatSection from "@/components/ChatSection";

export default function Home() {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [fileName, setFileName] = useState<string>("");

  const handleUploadSuccess = (id: string, name: string) => {
    setSessionId(id);
    setFileName(name);
  };

  const handleReset = () => {
    setSessionId(null);
    setFileName("");
  };

  return (
    <div className="container">
      <div className="header">
        <h1> AI Document Chat</h1>
        <p>Upload a PDF and ask questions about it</p>
      </div>

      {!sessionId ? (
        <UploadSection onUploadSuccess={handleUploadSuccess} />
      ) : (
        <ChatSection
          sessionId={sessionId}
          fileName={fileName}
          onReset={handleReset}
        />
      )}
    </div>
  );
}
