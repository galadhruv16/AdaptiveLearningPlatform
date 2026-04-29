"use client";

import { FormEvent, useState } from "react";

import { apiRequest } from "@/lib/api/client";
import { setLocalValue } from "@/lib/utils/storage";

type UploadResponse = {
  document_id: string;
  status: string;
  uploaded_at: string;
};

export default function UploadPage() {
  const [file, setFile] = useState<File | null>(null);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleUpload(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!file) {
      setMessage("Select a file first.");
      return;
    }
    setLoading(true);
    setMessage("");

    try {
      const formData = new FormData();
      formData.append("file", file);

      const data = await apiRequest<UploadResponse>(
        "/v1/documents/upload",
        {
          method: "POST",
          body: formData,
        },
        true,
      );
      setLocalValue("alp_last_document_id", data.document_id);
      setMessage(`Upload complete. Document ID: ${data.document_id}`);
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Upload failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section>
      <h2>Upload Notes</h2>
      <form onSubmit={handleUpload}>
        <label>
          Note File
          <input
            type="file"
            onChange={(e) => setFile(e.target.files?.[0] || null)}
            required
          />
        </label>
        <button type="submit" disabled={loading}>
          {loading ? "Uploading..." : "Upload"}
        </button>
      </form>
      {message ? <p>{message}</p> : null}
    </section>
  );
}
