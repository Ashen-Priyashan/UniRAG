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
      setDocuments((current) => [
        { ...document, uploaded_at: new Date().toISOString() },
        ...current.filter((item) => item.document_id !== document.document_id),
      ]);
    },
    recordQuestion: () => setQuestionsAsked((count) => count + 1),
  }), [documents, questionsAsked]);

  return <AppDataContext.Provider value={value}>{children}</AppDataContext.Provider>;
}
