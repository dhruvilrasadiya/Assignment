import { useState, useRef, useEffect } from "react";

function ChatBox({ messages, onSend }) {
  const [input, setInput] = useState("");
  const scrollRef = useRef();

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages]);

  const handleSend = () => {
    if (!input.trim()) return;
    onSend(input);
    setInput("");
  };

  return (
    <div className="bg-white rounded-lg shadow p-4 flex flex-col h-[600px]">
      <div ref={scrollRef} className="flex-1 overflow-y-auto mb-4 space-y-2">
        {messages.length === 0 && (
          <div className="text-gray-500">No messages yet — ask a question!</div>
        )}
        {messages.map((msg, i) => (
          <div
            key={i}
            className={`p-2 rounded max-w-[90%] ${
              msg.role === "user" ? "bg-blue-100 self-end text-right" : "bg-gray-100"
            }`}
          >
            <p>{msg.content}</p>
            {/* show citations if available */}
            {msg.citations && (
              <div className="text-xs text-gray-600 mt-2">
                <div>
                  Sources:{" "}
                  {msg.citations.map((c, idx) => (
                    <span key={idx}>[{c.source}] </span>
                  ))}
                </div>
                <div className="mt-1 italic text-xs text-gray-500">{msg.disclaimer}</div>
              </div>
            )}
          </div>
        ))}
      </div>

      <div className="flex gap-2">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          className="flex-1 border rounded p-2"
          placeholder="Ask a healthcare question..."
          onKeyDown={(e) => {
            if (e.key === "Enter") handleSend();
          }}
        />
        <button
          onClick={handleSend}
          className="bg-green-500 text-white px-4 py-2 rounded"
        >
          Send
        </button>
      </div>
    </div>
  );
}

export default ChatBox;
