import { useMemo, useState } from "react";
import type { ReactNode } from "react";

import { AppDataContext } from "./appDataContext";
import type { AppDataContextValue } from "./appDataContext";
import type { SessionDocument, UploadedDocument } from "../types/document";

export function AppDataProvider({ children }: { children: ReactNode }) {
  const [documents, setDocuments] = useState<SessionDocument[]>([]);
  const [questionsAsked, setQuestionsAsked] = useState(0);

  const value = useMemo<AppDataContextValue>(() => ({
    documents,
    questionsAsked,
    addDocument: (document: UploadedDocument) => {
      const sessionDocument: SessionDocument = {
        document_id: document.document_id,
        filename: document.filename,
        total_pages: document.total_pages,
        metadata: document.metadata,
        total_chunks: document.total_chunks,
        ingestion_status: document.ingestion_status,
        uploaded_at: new Date().toISOString(),
      };
      setDocuments((current) => [
        sessionDocument,
        ...current.filter((item) => item.document_id !== sessionDocument.document_id),
      ]);
    },
    recordQuestion: () => setQuestionsAsked((count) => count + 1),
  }), [documents, questionsAsked]);

  return <AppDataContext.Provider value={value}>{children}</AppDataContext.Provider>;
}
