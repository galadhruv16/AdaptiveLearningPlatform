"use client";

import { FormEvent, useEffect, useState } from "react";

import { apiRequest } from "@/lib/api/client";
import { getLocalValue } from "@/lib/utils/storage";

type QuestionItem = {
  question_id: string;
  question_text: string;
};

type QuestionListResponse = {
  run_id: string;
  questions: QuestionItem[];
};

function sanitizeLegacyQuestionText(text: string): string {
  if (/^Based on this source idea:/i.test(text)) {
    return "Analyze the key concept from your notes and explain its implications with evidence and trade-offs.";
  }
  if (/^Using the idea in this note segment,/i.test(text)) {
    return "Apply the key concept from your notes to solve a practical problem and justify your approach.";
  }
  if (/^From the provided notes:/i.test(text)) {
    return "Compare and contrast two related approaches from your notes and justify when each should be used.";
  }
  if (
    /^A learner applies this concept in a real classroom context:/i.test(text)
  ) {
    return "Analyze the scenario and propose a reasoned solution using concepts from your notes.";
  }
  return text;
}

export default function QuestionsPage() {
  const [runId, setRunId] = useState("");
  const [questions, setQuestions] = useState<QuestionItem[]>([]);
  const [message, setMessage] = useState("");

  useEffect(() => {
    setRunId(getLocalValue("alp_last_run_id"));
  }, []);

  async function handleFetch(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setMessage("");
    try {
      const response = await apiRequest<QuestionListResponse>(
        `/v1/questions/${runId}`,
        {},
        true,
      );
      setQuestions(response.questions);
      if (!response.questions.length) {
        setMessage("No questions found for this run.");
      }
    } catch (error) {
      setQuestions([]);
      setMessage(
        error instanceof Error ? error.message : "Failed to fetch questions",
      );
    }
  }

  return (
    <section>
      <h2>Questions</h2>
      <form onSubmit={handleFetch}>
        <label>
          Run ID
          <input
            value={runId}
            onChange={(e) => setRunId(e.target.value)}
            required
          />
        </label>
        <button type="submit">Load Questions</button>
      </form>
      {message ? <p>{message}</p> : null}
      {questions.length ? (
        <ol>
          {questions.map((question) => (
            <li key={question.question_id} className="question-card">
              <h3>{sanitizeLegacyQuestionText(question.question_text)}</h3>
            </li>
          ))}
        </ol>
      ) : null}
    </section>
  );
}
