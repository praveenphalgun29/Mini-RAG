"use client";

import { useState } from "react";

interface UploadSectionProps {
  onUploadSuccess: (sessionId: string, fileName: string) => void;
}

export default function UploadSection({ onUploadSuccess }: UploadSectionProps) {
  const [file, setFile] = useState<File | null>(null);
  const [status, setStatus] = useState<"idle" | "loading" | "success" | "error">("idle");
  const [message, setMessage] = useState("");

  const handleUpload = async () => {
    if (!file) return;

    const formData = new FormData();
    formData.append("file", file);

    setStatus("loading");
    setMessage("Processing your PDF...");

    try {
      const res = await fetch("http://localhost:8000/upload", {
        method: "POST",
        body: formData,
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.detail || "Upload failed");
      }

      setStatus("success");
      setMessage(` ${data.total_chunks} chunks indexed. You can now chat!`);
      onUploadSuccess(data.session_id, file.name);

    } catch (err: any) {
      setStatus("error");
      setMessage(err.message || "Something went wrong");
    }
  };

  return (
    <div className="upload-card">
      <h2> Upload a PDF Document</h2>

      <input
        type="file"
        accept=".pdf"
        className="file-input"
        onChange={(e) => setFile(e.target.files?.[0] || null)}
      />

      <button
        className="btn btn-primary"
        onClick={handleUpload}
        disabled={!file || status === "loading"}
      >
        {status === "loading" ? "Processing..." : "Upload & Index PDF"}
      </button>

      {message && (
        <p className={`status-msg status-${status}`}>
          {message}
        </p>
      )}
    </div>
  );
}
