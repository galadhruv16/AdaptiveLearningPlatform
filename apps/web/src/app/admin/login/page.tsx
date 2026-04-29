"use client";

import { FormEvent, useState } from "react";

import { apiRequest, setAuthToken } from "@/lib/api/client";

type AuthResponse = {
  access_token: string;
  token_type: string;
};

export default function AdminLoginPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    setMessage("");
    try {
      const response = await apiRequest<AuthResponse>("/v1/auth/admin/login", {
        method: "POST",
        body: JSON.stringify({ email, password }),
      });
      setAuthToken(response.access_token);
      setMessage("Admin login successful. Redirecting...");
      window.location.href = "/admin";
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Login failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section>
      <h2>Admin Login</h2>
      <form onSubmit={handleSubmit}>
        <label>
          Email
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
        </label>
        <label>
          Password
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            minLength={8}
            required
          />
        </label>
        <button type="submit" disabled={loading}>
          {loading ? "Logging in..." : "Login"}
        </button>
      </form>
      {message ? <p>{message}</p> : null}
    </section>
  );
}
