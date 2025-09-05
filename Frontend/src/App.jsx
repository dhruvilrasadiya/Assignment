import { useState, useEffect } from "react";
import axios from "axios";
import FileUpload from "./components/FileUpload";
import ChatBox from "./components/ChatBox";
import DocumentList from "./components/DocumentList";

function App() {
  const [documents, setDocuments] = useState([]);
  const [metaStore, setMetaStore] = useState({});
  const [messages, setMessages] = useState([]);

  const fetchDocs = async () => {
    try {
      const res = await axios.get("http://127.0.0.1:8000/docs");
      setDocuments(res.data.documents || []);
      setMetaStore(res.data.meta_store || {});
    } catch (e) {
      console.error("Failed to fetch docs", e);
    }
  };

  useEffect(() => {
    fetchDocs();
  }, []);

  const handleSendMessage = async (query) => {
    try {
      const res = await axios.post("http://127.0.0.1:8000/query", {
        query,
        top_k: 3,
      });
      const { answer, citations, disclaimer } = res.data;

      setMessages((prev) => [
        ...prev,
        { role: "user", content: query },
        { role: "assistant", content: answer, citations, disclaimer },
      ]);
    } catch (err) {
      console.error(err);
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: "Error: failed to get answer." },
      ]);
    }
  };

  return (
    <div className="min-h-screen flex flex-col items-center p-6 bg-gray-100">
      <h1 className="text-2xl font-bold mb-4">Healthcare RAG Chat</h1>

      <div className="w-full max-w-6xl">
        <FileUpload onUpload={fetchDocs} />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 w-full max-w-6xl mt-6">
        <div className="md:col-span-2">
          <ChatBox messages={messages} onSend={handleSendMessage} />
        </div>
        <div>
          <DocumentList documents={documents} metaStore={metaStore} />
        </div>
      </div>
    </div>
  );
}

export default App;
