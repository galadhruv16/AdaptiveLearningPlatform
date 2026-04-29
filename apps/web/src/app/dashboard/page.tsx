"use client";

import { useEffect, useState } from "react";

import { apiRequest } from "@/lib/api/client";

type UserProfile = {
  id: number;
  name: string;
  email: string;
};

type DocumentListResponse = {
  documents: Array<{
    document_id: string;
    original_filename: string;
    status: string;
    created_at: string;
  }>;
};

export default function DashboardPage() {
  const [user, setUser] = useState<UserProfile | null>(null);
  const [documentCount, setDocumentCount] = useState(0);
  const [message, setMessage] = useState("");

  useEffect(() => {
    async function loadDashboard() {
      try {
        const profile = await apiRequest<UserProfile>("/v1/auth/me", {}, true);
        const documents = await apiRequest<DocumentListResponse>(
          "/v1/documents",
          {},
          true,
        );
        setUser(profile);
        setDocumentCount(documents.documents.length);
      } catch (error) {
        setMessage(
          error instanceof Error ? error.message : "Unable to load dashboard",
        );
      }
    }
    loadDashboard();
  }, []);

  return (
    <section>
      <h2>Dashboard</h2>
      {message ? <p>{message}</p> : null}
      {user ? (
        <div>
          <p>
            Welcome, {user.name} ({user.email})
          </p>
          <p>Uploaded documents: {documentCount}</p>
        </div>
      ) : (
        <p>Login or register to begin.</p>
      )}
    </section>
  );
}
