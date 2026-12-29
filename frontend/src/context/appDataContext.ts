import { createContext } from "react";

import type { SessionDocument, UploadedDocument } from "../types/document";

export interface AppDataContextValue {
  documents: SessionDocument[];
  questionsAsked: number;
  addDocument: (document: UploadedDocument) => void;
  recordQuestion: () => void;
}

export const AppDataContext = createContext<AppDataContextValue | null>(null);
