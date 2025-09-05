import { useState } from "react";

function DocumentList({ documents = [], metaStore = {} }) {
  const [selectedDoc, setSelectedDoc] = useState(null);

  const docs = metaStore.documents || {};

  return (
    <div className="bg-white rounded-lg shadow p-4 h-[600px] overflow-y-auto">
      <h2 className="text-lg font-semibold mb-2">Uploaded Documents</h2>

      {documents.length === 0 && <div className="text-gray-500">No documents uploaded</div>}

      <ul className="space-y-2">
        {documents.map((doc, i) => (
          <li key={i} className="flex justify-between items-start">
            <div>
              <button
                onClick={() => setSelectedDoc(doc)}
                className="text-left text-sm text-blue-600 hover:underline"
              >
                📄 {doc}
              </button>
              <div className="text-xs text-gray-500">
                {docs[doc] ? `${docs[doc].length} chunks` : "No chunks"}
              </div>
            </div>
          </li>
        ))}
      </ul>

      <hr className="my-4" />

      <div>
        <h3 className="font-semibold">Document Excerpts</h3>
        {!selectedDoc && <div className="text-xs text-gray-500 mt-2">Select a document to view excerpts</div>}
        {selectedDoc && (
          <div className="mt-2 space-y-2">
            <div className="text-sm font-medium">Excerpts for: {selectedDoc}</div>
            <div className="text-xs text-gray-600">
              {docs[selectedDoc] && docs[selectedDoc].length > 0 ? (
                docs[selectedDoc].map((chunk, idx) => (
                  <div key={idx} className="p-2 border rounded mb-1">
                    <div className="text-xs text-gray-700 whitespace-pre-line">{chunk.text_excerpt}</div>
                    <div className="text-[10px] text-gray-400 mt-1">chunk_id: {chunk.chunk_id}</div>
                  </div>
                ))
              ) : (
                <div className="text-xs text-gray-500">No excerpts available for this document.</div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default DocumentList;
