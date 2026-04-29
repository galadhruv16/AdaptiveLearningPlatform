"use client";

import { useEffect, useState } from "react";

import { apiRequest } from "@/lib/api/client";

type RunItem = {
  run_id: string;
  status: string;
  difficulty: string;
  created_at: string;
};

type HistoryResponse = {
  runs: RunItem[];
};

export default function HistoryPage() {
  const [runs, setRuns] = useState<RunItem[]>([]);
  const [message, setMessage] = useState("");

  useEffect(() => {
    async function loadHistory() {
      try {
        const response = await apiRequest<HistoryResponse>(
          "/v1/history/runs",
          {},
          true,
        );
        setRuns(response.runs);
      } catch (error) {
        setMessage(
          error instanceof Error ? error.message : "Unable to load history",
        );
      }
    }
    loadHistory();
  }, []);

  return (
    <section>
      <h2>History</h2>
      {message ? <p>{message}</p> : null}
      {runs.length ? (
        <ul>
          {runs.map((run) => (
            <li key={run.run_id}>
              {run.run_id} | {run.status} | {run.difficulty} |{" "}
              {new Date(run.created_at).toLocaleString()}
            </li>
          ))}
        </ul>
      ) : (
        <p>No runs yet.</p>
      )}
    </section>
  );
}
