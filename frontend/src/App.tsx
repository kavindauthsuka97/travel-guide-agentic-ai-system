import { useState } from "react";
import { Bot, User, Loader2, Send } from "lucide-react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import "./index.css";

type Message = {
  role: "user" | "assistant";
  content: string;
};

const STREAM_API_URL = "http://127.0.0.1:8000/chat/stream";

function App() {
  const [messages, setMessages] = useState<Message[]>([
    {
      role: "assistant",
      content:
        "Hi! I am your Travel Guide AI. Ask me to plan a trip, estimate a budget, or suggest places to visit.",
    },
  ]);

  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [sessionId] = useState(() => crypto.randomUUID());

  const appendToLastAssistantMessage = (text: string) => {
    setMessages((prev) => {
      const updatedMessages = [...prev];
      const lastIndex = updatedMessages.length - 1;

      if (lastIndex >= 0 && updatedMessages[lastIndex].role === "assistant") {
        updatedMessages[lastIndex] = {
          ...updatedMessages[lastIndex],
          content: updatedMessages[lastIndex].content + text,
        };
      }

      return updatedMessages;
    });
  };

  const parseSSEBlock = (block: string) => {
    const lines = block.split("\n");
    let eventType = "";
    let dataString = "";

    for (const line of lines) {
      if (line.startsWith("event:")) {
        eventType = line.replace("event:", "").trim();
      }

      if (line.startsWith("data:")) {
        dataString = line.replace("data:", "").trim();
      }
    }

    if (!dataString) return null;

    try {
      return {
        eventType,
        data: JSON.parse(dataString),
      };
    } catch {
      return null;
    }
  };

  const sendMessage = async () => {
    if (!input.trim()) return;

    const userMessage = input.trim();

    setMessages((prev) => [
      ...prev,
      { role: "user", content: userMessage },
      { role: "assistant", content: "" },
    ]);

    setInput("");
    setLoading(true);

    try {
      const response = await fetch(STREAM_API_URL, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          message: userMessage,
          session_id: sessionId,
        }),
      });

      if (!response.ok || !response.body) {
        throw new Error("Streaming request failed");
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder("utf-8");
      let buffer = "";

      while (true) {
        const { value, done } = await reader.read();

        if (done) break;

        buffer += decoder.decode(value, { stream: true });

        const blocks = buffer.split("\n\n");
        buffer = blocks.pop() || "";

        for (const block of blocks) {
          const parsed = parseSSEBlock(block);
          if (!parsed) continue;

          if (parsed.eventType === "token") {
            appendToLastAssistantMessage(parsed.data.content || "");
          }

          if (parsed.eventType === "error") {
            appendToLastAssistantMessage(
              parsed.data.message || "An error occurred."
            );
          }
        }
      }
    } catch {
      appendToLastAssistantMessage(
        "Sorry, something went wrong. Please make sure the FastAPI backend is running."
      );
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (event: React.KeyboardEvent<HTMLInputElement>) => {
    if (event.key === "Enter" && !loading) {
      sendMessage();
    }
  };

  return (
    <div className="app">
      <div className="chat-container">
        <header className="chat-header">
          <div>
            <h1>Travel Guide Agentic AI</h1>
            <p>
              Multi-agent travel planning with MCP tools, memory, and guardrails
            </p>
          </div>
        </header>

        <main className="chat-window">
          {messages.map((message, index) => (
            <div
              key={index}
              className={`message-row ${
                message.role === "user" ? "user-row" : "assistant-row"
              }`}
            >
              <div className="avatar">
                {message.role === "user" ? (
                  <User size={20} />
                ) : (
                  <Bot size={20} />
                )}
              </div>

              <div className={`message-bubble ${message.role}`}>
                {message.role === "assistant" ? (
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>
                    {message.content ||
                      (loading && index === messages.length - 1
                        ? "Thinking with travel agents..."
                        : "")}
                  </ReactMarkdown>
                ) : (
                  message.content
                )}
              </div>
            </div>
          ))}

          {loading && (
            <div className="loading-indicator">
              <Loader2 className="spin" size={18} />
              Running agents and MCP tools...
            </div>
          )}
        </main>

        <footer className="chat-input-area">
          <input
            value={input}
            onChange={(event) => setInput(event.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Example: Plan a 3-day trip to Sri Lanka with food and attractions"
            disabled={loading}
          />

          <button onClick={sendMessage} disabled={loading || !input.trim()}>
            <Send size={18} />
            Send
          </button>
        </footer>
      </div>
    </div>
  );
}

export default App;