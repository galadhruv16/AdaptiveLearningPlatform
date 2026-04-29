"use client";

import { FormEvent, useEffect, useRef, useState } from "react";

import { apiRequest } from "@/lib/api/client";
import { getLocalValue, setLocalValue } from "@/lib/utils/storage";

type RunResponse = {
  run_id: string;
  status: string;
  created_at: string;
};

const BLOOM_LEVELS = [
  { value: "remember", label: "Remember" },
  { value: "understand", label: "Understand" },
  { value: "apply", label: "Apply" },
  { value: "analyze", label: "Analyze" },
  { value: "evaluate", label: "Evaluate" },
  { value: "create", label: "Create" },
];

const QUESTION_TYPES = [
  { value: "analytical", label: "Analytical" },
  { value: "application", label: "Application" },
  { value: "case-based", label: "Case-based" },
  { value: "compare-and-contrast", label: "Compare & Contrast" },
  { value: "scenario-based", label: "Scenario-based" },
  { value: "justify-evaluate", label: "Justify / Evaluate" },
  { value: "error-detection", label: "Error Detection" },
  { value: "process-explanation", label: "Process Explanation" },
  { value: "concept-linking", label: "Concept Linking" },
];

/* ── Multi-select dropdown component ──────────────────────────── */
function MultiSelectDropdown({
  id,
  label,
  options,
  selected,
  onChange,
}: {
  id: string;
  label: string;
  options: { value: string; label: string }[];
  selected: string[];
  onChange: (next: string[]) => void;
}) {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  /* close on outside click */
  useEffect(() => {
    function handler(e: MouseEvent) {
      if (ref.current && !ref.current.contains(e.target as Node)) {
        setOpen(false);
      }
    }
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, []);

  function toggle(value: string) {
    onChange(
      selected.includes(value)
        ? selected.filter((v) => v !== value)
        : [...selected, value],
    );
  }

  const summary =
    selected.length === 0
      ? "Select…"
      : selected.length <= 2
        ? selected
            .map((v) => options.find((o) => o.value === v)?.label ?? v)
            .join(", ")
        : `${selected.length} selected`;

  return (
    <div ref={ref} className="multi-select" id={id}>
      <span className="multi-select-label">{label}</span>
      <button
        type="button"
        className="multi-select-trigger"
        onClick={() => setOpen((o) => !o)}
        aria-expanded={open}
      >
        <span>{summary}</span>
        <span className="multi-select-arrow">{open ? "▲" : "▼"}</span>
      </button>
      {open && (
        <div className="multi-select-menu">
          {options.map((opt) => (
            <label key={opt.value} className="multi-select-option">
              <input
                type="checkbox"
                checked={selected.includes(opt.value)}
                onChange={() => toggle(opt.value)}
              />
              {opt.label}
            </label>
          ))}
        </div>
      )}
    </div>
  );
}

/* ── Generate page ────────────────────────────────────────────── */
export default function GeneratePage() {
  const [documentId, setDocumentId] = useState("");
  const [questionCount, setQuestionCount] = useState(5);
  const [difficulty, setDifficulty] = useState("medium");
  const [bloomLevels, setBloomLevels] = useState<string[]>(["analyze"]);
  const [questionTypes, setQuestionTypes] = useState<string[]>([
    "analytical",
    "application",
  ]);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    setDocumentId(getLocalValue("alp_last_document_id"));
  }, []);

  async function handleGenerate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    setMessage("");
    try {
      const payload = {
        document_id: documentId,
        question_count: questionCount,
        difficulty,
        bloom_levels: bloomLevels,
        question_types: questionTypes,
      };

      const run = await apiRequest<RunResponse>(
        "/v1/generation/runs",
        {
          method: "POST",
          body: JSON.stringify(payload),
        },
        true,
      );

      setLocalValue("alp_last_run_id", run.run_id);
      setMessage(`Generation completed. Run ID: ${run.run_id}`);
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Generation failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section>
      <h2>Generate Questions</h2>
      <form onSubmit={handleGenerate}>
        <label>
          Document ID
          <input
            value={documentId}
            onChange={(e) => setDocumentId(e.target.value)}
            required
          />
        </label>
        <label>
          Question Count
          <input
            type="number"
            value={questionCount}
            min={1}
            max={25}
            onChange={(e) => setQuestionCount(Number(e.target.value))}
            required
          />
        </label>
        <label>
          Difficulty
          <select
            value={difficulty}
            onChange={(e) => setDifficulty(e.target.value)}
          >
            <option value="easy">Easy</option>
            <option value="medium">Medium</option>
            <option value="hard">Hard</option>
          </select>
        </label>

        <MultiSelectDropdown
          id="bloom-levels-select"
          label="Bloom's Taxonomy Levels"
          options={BLOOM_LEVELS}
          selected={bloomLevels}
          onChange={setBloomLevels}
        />

        <MultiSelectDropdown
          id="question-types-select"
          label="Question Types"
          options={QUESTION_TYPES}
          selected={questionTypes}
          onChange={setQuestionTypes}
        />

        <button type="submit" disabled={loading || bloomLevels.length === 0 || questionTypes.length === 0}>
          {loading ? "Generating…" : "Generate"}
        </button>
      </form>
      {message ? <p className="gen-message">{message}</p> : null}
    </section>
  );
}
