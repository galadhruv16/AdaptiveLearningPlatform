import Link from "next/link";

export default function HomePage() {
  return (
    <section>
      <h2>Start Here</h2>
      <p>
        Register, upload notes, generate grounded subjective questions, and
        review your history.
      </p>
      <p>
        Start with <Link href="/register">Register</Link> or{" "}
        <Link href="/login">Login</Link>.
      </p>
    </section>
  );
}
