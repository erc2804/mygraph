import { useState, useRef } from "react";
import axios from "axios";
import GraphView, { type Graph } from "./components/GraphView";

const API = import.meta.env.VITE_API_URL ?? "http://localhost:3001";

export default function App() {
  const [tab, setTab] = useState<"write" | "read">("write");
  const [text, setText] = useState("");
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [loading, setLoading] = useState(false);
  const [uploadLoading, setUploadLoading] = useState(false);
  const [graph, setGraph] = useState<Graph | null>(null);
  const [notice, setNotice] = useState<{
    type: "info" | "error" | "success";
    message: string;
  } | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  async function handleExtract() {
    setLoading(true);
    setNotice(null);
    try {
      const res = await axios.post(`${API}/extract`, { text });
      if (res.data.nodes.length === 0) {
        setNotice({
          type: "info",
          message:
            "Keine Entitäten gefunden – schreib etwas über dich, Orte, Personen oder Interessen.",
        });
        setGraph(null);
      } else {
        setGraph(res.data);
        setText("");
      }
    } catch {
      setNotice({
        type: "error",
        message: "Etwas ist schiefgelaufen. Bitte versuche es erneut.",
      });
    } finally {
      setLoading(false);
    }
  }

  async function handleUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;

    setUploadLoading(true);
    setNotice(null);
    setGraph(null);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await axios.post(`${API}/upload`, formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      if (res.data.nodes.length === 0) {
        setNotice({
          type: "info",
          message: "Keine Entitäten gefunden in der Datei.",
        });
      } else {
        setGraph(res.data);
        setNotice({
          type: "success",
          message: `${res.data.nodes.length} Entitäten und ${res.data.edges.length} Beziehungen aus der Datei extrahiert.`,
        });
      }
    } catch {
      setNotice({
        type: "error",
        message: "Datei konnte nicht verarbeitet werden.",
      });
    } finally {
      setUploadLoading(false);
      if (fileInputRef.current) fileInputRef.current.value = "";
    }
  }

  async function handleQuery() {
    setLoading(true);
    setNotice(null);
    setAnswer("");
    try {
      const res = await axios.post(`${API}/query`, { question });
      setAnswer(res.data.answer);
    } catch {
      setNotice({
        type: "error",
        message: "Etwas ist schiefgelaufen. Bitte versuche es erneut.",
      });
    } finally {
      setLoading(false);
    }
  }

  const alertClass = {
    info: "alert-info",
    error: "alert-error",
    success: "alert-success",
  };

  return (
    <div className="min-h-screen bg-base-200 p-8">
      <div className="max-w-2xl mx-auto">
        <h1 className="text-3xl font-bold mb-8">MyGraph</h1>

        <div role="tablist" className="tabs tabs-box gap-2 mb-6">
          <button
            role="tab"
            className={`tab text-base font-medium transition-all ${
              tab === "write"
                ? "tab-active text-primary font-bold"
                : "text-base-content/60 hover:text-base-content"
            }`}
            onClick={() => {
              setTab("write");
              setGraph(null);
              setNotice(null);
            }}
          >
            Schreiben
          </button>
          <button
            role="tab"
            className={`tab text-base font-medium transition-all ${
              tab === "read"
                ? "tab-active text-primary font-bold"
                : "text-base-content/60 hover:text-base-content"
            }`}
            onClick={() => {
              setTab("read");
              setGraph(null);
              setNotice(null);
            }}
          >
            Lesen
          </button>
        </div>

        {notice && (
          <div className={`alert ${alertClass[notice.type]} mb-4`}>
            <span>{notice.message}</span>
          </div>
        )}

        {tab === "write" && (
          <div className="flex flex-col gap-4">
            <div className="card bg-base-100 shadow">
              <div className="card-body flex flex-col gap-4">
                <p className="text-base-content/60 text-sm">
                  Schreib etwas über dich – Personen, Orte, Interessen,
                  Beziehungen.
                </p>
                <textarea
                  className="textarea textarea-bordered w-full"
                  rows={5}
                  placeholder="Ich wohne in Ratingen, arbeite als Frontend-Entwickler und mag Kaffee..."
                  value={text}
                  onChange={(e) => {
                    setText(e.target.value);
                    setGraph(null);
                    setNotice(null);
                  }}
                />
                <button
                  className="btn btn-primary self-start"
                  onClick={handleExtract}
                  disabled={loading || uploadLoading || !text}
                >
                  {loading ? (
                    <span className="loading loading-spinner loading-sm" />
                  ) : (
                    "In Graph speichern"
                  )}
                </button>
              </div>
            </div>

            <div className="card bg-base-100 shadow">
              <div className="card-body flex flex-col gap-4">
                <p className="text-base-content/60 text-sm">
                  Oder lade eine Datei hoch – PDF, DOCX oder TXT werden
                  unterstützt.
                </p>
                <input
                  ref={fileInputRef}
                  type="file"
                  accept=".pdf,.docx,.doc,.txt,.md"
                  className="file-input file-input-bordered w-full"
                  onChange={handleUpload}
                  disabled={loading || uploadLoading}
                />
                {uploadLoading && (
                  <div className="flex items-center gap-3 text-sm text-base-content/60">
                    <span className="loading loading-spinner loading-sm" />
                    Datei wird verarbeitet – das kann bei großen Dateien etwas
                    dauern...
                  </div>
                )}
              </div>
            </div>

            {graph && <GraphView graph={graph} />}
          </div>
        )}

        {tab === "read" && (
          <div className="card bg-base-100 shadow">
            <div className="card-body flex flex-col gap-4">
              <p className="text-base-content/60 text-sm">
                Stelle eine Frage über das was du gespeichert hast.
              </p>
              <input
                className="input input-bordered w-full"
                placeholder="Was sind meine Interessen?"
                value={question}
                onChange={(e) => {
                  setQuestion(e.target.value);
                  setNotice(null);
                }}
                onKeyDown={(e) => e.key === "Enter" && handleQuery()}
              />
              <button
                className="btn btn-primary self-start"
                onClick={handleQuery}
                disabled={loading || !question}
              >
                {loading ? (
                  <span className="loading loading-spinner loading-sm" />
                ) : (
                  "Fragen"
                )}
              </button>
              {answer && (
                <div className="bg-base-200 rounded-lg p-4 text-sm leading-relaxed">
                  {answer}
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
