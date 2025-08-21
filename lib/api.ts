// API service for connecting with FastAPI backend

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api';

// Generic API function with error handling
async function apiRequest<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const url = `${API_BASE_URL}${endpoint}`;
  
  const defaultHeaders: Record<string, string> = {};
  
  // Only add Content-Type for non-FormData requests
  if (!(options.body instanceof FormData)) {
    defaultHeaders['Content-Type'] = 'application/json';
  }

  const response = await fetch(url, {
    ...options,
    headers: {
      ...defaultHeaders,
      ...options.headers,
    },
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({ message: 'Network error' }));
    throw new Error(errorData.message || `HTTP error! status: ${response.status}`);
  }

  return response.json();
}

// Document API functions
export const documentAPI = {
  // Upload a document
  upload: async (file: File, userId: string, extractFlashcards: boolean = true) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('user_id', userId);
    formData.append('extract_flashcards', extractFlashcards.toString());

    return apiRequest('/documents/upload', {
      method: 'POST',
      body: formData,
    });
  },

  // Get user documents
  getUserDocuments: async (userId: string, skip: number = 0, limit: number = 20) => {
    return apiRequest(`/documents/user/${userId}?skip=${skip}&limit=${limit}`);
  },

  // Get specific document
  getDocument: async (documentId: string, userId: string) => {
    return apiRequest(`/documents/${documentId}?user_id=${userId}`);
  },

  // Delete document
  deleteDocument: async (documentId: string, userId: string) => {
    return apiRequest(`/documents/${documentId}?user_id=${userId}`, {
      method: 'DELETE',
    });
  },

  // Get document analysis
  getDocumentAnalysis: async (documentId: string, userId: string) => {
    return apiRequest(`/documents/${documentId}/analysis?user_id=${userId}`);
  },
};

// Flashcard API functions
export const flashcardAPI = {
  // Get document flashcards
  getDocumentFlashcards: async (documentId: string, userId: string, skip: number = 0, limit: number = 50) => {
    return apiRequest(`/flashcards/document/${documentId}?user_id=${userId}&skip=${skip}&limit=${limit}`);
  },

  // Get user flashcards
  getUserFlashcards: async (
    userId: string,
    documentId?: string,
    difficulty?: string,
    skip: number = 0,
    limit: number = 50
  ) => {
    const params = new URLSearchParams({
      skip: skip.toString(),
      limit: limit.toString(),
    });
    
    if (documentId) params.append('document_id', documentId);
    if (difficulty) params.append('difficulty', difficulty);

    return apiRequest(`/flashcards/user/${userId}?${params}`);
  },

  // Get specific flashcard
  getFlashcard: async (flashcardId: string, userId: string) => {
    return apiRequest(`/flashcards/${flashcardId}?user_id=${userId}`);
  },

  // Update flashcard progress
  updateFlashcardProgress: async (
    flashcardId: string,
    userId: string,
    correct: boolean,
    timeTaken?: number
  ) => {
    const body: any = { correct };
    if (timeTaken !== undefined) body.time_taken = timeTaken;

    return apiRequest(`/flashcards/${flashcardId}/update?user_id=${userId}`, {
      method: 'PUT',
      body: JSON.stringify(body),
    });
  },

  // Get due flashcards
  getDueFlashcards: async (userId: string, limit: number = 20) => {
    return apiRequest(`/flashcards/user/${userId}/due?limit=${limit}`);
  },

  // Delete flashcard
  deleteFlashcard: async (flashcardId: string, userId: string) => {
    return apiRequest(`/flashcards/${flashcardId}?user_id=${userId}`, {
      method: 'DELETE',
    });
  },
};

// Query API functions
export const queryAPI = {
  // Semantic search
  semanticSearch: async (
    query: string,
    userId: string,
    documentId?: string,
    topK: number = 5
  ) => {
    return apiRequest('/query/semantic', {
      method: 'POST',
      body: JSON.stringify({
        query,
        user_id: userId,
        document_id: documentId,
        top_k: topK,
      }),
    });
  },

  // Question answering
  questionAnswering: async (
    question: string,
    userId: string,
    documentId?: string,
    contextChunks: number = 3
  ) => {
    return apiRequest('/query/qa', {
      method: 'POST',
      body: JSON.stringify({
        question,
        user_id: userId,
        document_id: documentId,
        context_chunks: contextChunks,
      }),
    });
  },

  // Generate summary
  generateSummary: async (
    userId: string,
    documentId?: string,
    summaryType: 'brief' | 'comprehensive' | 'bullet_points' = 'comprehensive'
  ) => {
    return apiRequest('/query/summary', {
      method: 'POST',
      body: JSON.stringify({
        user_id: userId,
        document_id: documentId,
        summary_type: summaryType,
      }),
    });
  },

  // Get user stats
  getUserStats: async (userId: string) => {
    return apiRequest(`/query/stats/${userId}`);
  },

  // Regenerate flashcards
  regenerateFlashcards: async (
    documentId: string,
    userId: string,
    numFlashcards: number = 10
  ) => {
    return apiRequest('/query/regenerate-flashcards', {
      method: 'POST',
      body: JSON.stringify({
        document_id: documentId,
        user_id: userId,
        num_flashcards: numFlashcards,
      }),
    });
  },
};

// Health check
export const healthAPI = {
  check: async () => {
    return apiRequest('/health');
  },
};

// Export all APIs
export const api = {
  documents: documentAPI,
  flashcards: flashcardAPI,
  query: queryAPI,
  health: healthAPI,
};

export default api;
