import { createContext } from "react";

import type { DocumentListItem, UploadedDocument } from "../types/document";

export interface AppDataContextValue {
  documents: DocumentListItem[];
  isLoadingDocuments: boolean;
  documentsError: string;
  questionsAsked: number;
  addDocument: (document: UploadedDocument) => void;
  removeDocument: (documentId: string) => void;
  refreshDocuments: () => Promise<void>;
  recordQuestion: () => void;
}

export const AppDataContext = createContext<AppDataContextValue | null>(null);
