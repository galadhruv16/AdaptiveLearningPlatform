"use client";

import Link from "next/link";

import { useEffect, useState } from "react";

import { apiRequest } from "@/lib/api/client";

type MetricsResponse = {
  users: number;
  documents: number;
  generation_runs: number;
  questions: number;
};

export default function AdminPage() {
  const [metrics, setMetrics] = useState<MetricsResponse | null>(null);
  const [message, setMessage] = useState("");

  useEffect(() => {
    async function loadMetrics() {
      try {
        const response = await apiRequest<MetricsResponse>(
          "/v1/admin/metrics",
          {},
          true,
        );
        setMetrics(response);
      } catch (error) {
        setMessage(
          error instanceof Error ? error.message : "Unable to load metrics",
        );
      }
    }
    loadMetrics();
  }, []);

  return (
    <section>
      <h2>Admin Metrics</h2>
      {message ? (
        <p>
          {message} <Link href="/admin/login">Admin login</Link>
        </p>
      ) : null}
      {metrics ? (
        <ul>
          <li>Users: {metrics.users}</li>
          <li>Documents: {metrics.documents}</li>
          <li>Generation Runs: {metrics.generation_runs}</li>
          <li>Questions: {metrics.questions}</li>
        </ul>
      ) : (
        <p>Loading metrics...</p>
      )}
    </section>
  );
}
