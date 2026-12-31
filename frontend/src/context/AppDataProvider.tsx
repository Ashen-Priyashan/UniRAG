import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { ReactNode } from "react";

import { AppDataContext } from "./appDataContext";
import type { AppDataContextValue } from "./appDataContext";
import { getApiErrorMessage, getDocuments } from "../services/api";
import type { DocumentListItem, UploadedDocument } from "../types/document";

export function AppDataProvider({ children }: { children: ReactNode }) {
  const [documents, setDocuments] = useState<DocumentListItem[]>([]);
  const [isLoadingDocuments, setIsLoadingDocuments] = useState(true);
  const [documentsError, setDocumentsError] = useState("");
  const [questionsAsked, setQuestionsAsked] = useState(0);
  const requestVersion = useRef(0);

  const refreshDocuments = useCallback(async () => {
    const version = ++requestVersion.current;
    setIsLoadingDocuments(true);
    setDocumentsError("");

    try {
      const result = await getDocuments();
      if (version === requestVersion.current) {
        setDocuments(result.map((document) => ({ ...document, file_size_bytes: null })));
      }
    } catch (requestError: unknown) {
      if (version === requestVersion.current) {
        setDocumentsError(getApiErrorMessage(requestError, "Could not load saved documents."));
      }
    } finally {
      if (version === requestVersion.current) setIsLoadingDocuments(false);
    }
  }, []);

  useEffect(() => {
    let isCurrent = true;
    const version = ++requestVersion.current;

    getDocuments()
      .then((result) => {
        if (isCurrent && version === requestVersion.current) {
          setDocuments(result.map((document) => ({ ...document, file_size_bytes: null })));
          setDocumentsError("");
        }
      })
      .catch((requestError: unknown) => {
        if (isCurrent && version === requestVersion.current) {
          setDocumentsError(getApiErrorMessage(requestError, "Could not load saved documents."));
        }
      })
      .finally(() => {
        if (isCurrent && version === requestVersion.current) setIsLoadingDocuments(false);
      });

    return () => {
      isCurrent = false;
    };
  }, []);

  const value = useMemo<AppDataContextValue>(() => ({
    documents,
    isLoadingDocuments,
    documentsError,
    questionsAsked,
    addDocument: (document: UploadedDocument) => {
      requestVersion.current += 1;
      setIsLoadingDocuments(false);
      const listItem: DocumentListItem = {
        document_id: document.document_id,
        filename: document.filename,
        title: document.metadata.title,
        total_pages: document.total_pages,
        total_chunks: document.total_chunks,
        ingestion_status: document.ingestion_status,
        created_at: new Date().toISOString(),
        file_size_bytes: document.metadata.file_size_bytes,
        has_file: true,
      };
      setDocuments((current) => [
        listItem,
        ...current.filter((item) => item.document_id !== listItem.document_id),
      ]);
      setDocumentsError("");
    },
    removeDocument: (documentId: string) => {
      requestVersion.current += 1;
      setIsLoadingDocuments(false);
      setDocuments((current) => current.filter((document) => document.document_id !== documentId));
    },
    refreshDocuments,
    recordQuestion: () => setQuestionsAsked((count) => count + 1),
  }), [documents, isLoadingDocuments, documentsError, questionsAsked, refreshDocuments]);

  return <AppDataContext.Provider value={value}>{children}</AppDataContext.Provider>;
}
