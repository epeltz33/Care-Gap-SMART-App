import { useEffect, useState } from "react";

export default function App() {
  const [status, setStatus] = useState("checking…");

  useEffect(() => {
    fetch("/api/health", { credentials: "same-origin" })
      .then((r) => r.json())
      .then((d) => setStatus(d.status))
      .catch(() => setStatus("backend unreachable"));
  }, []);

  return (
    <main>
      <h1>CareGap</h1>
      <p>Backend: {status}</p>
      <a href="/auth/launch">Launch with SMART</a>
    </main>
  );
}
