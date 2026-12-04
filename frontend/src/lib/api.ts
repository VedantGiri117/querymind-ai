
import type {
  QueryRequest,
  QueryResponse,
} from '@/types/api'

import type {
  DatabaseSchema,
} from '@/types/schema'

const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ??
  'http://127.0.0.1:8000'
).replace(/\/+$/, '')

export class ApiError extends Error {
  readonly status: number

  constructor(message: string, status: number) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

async function getErrorMessage(
  response: Response,
): Promise<string> {
  try {
    const data: unknown = await response.json()

    if (
      typeof data === 'object' &&
      data !== null &&
      'detail' in data &&
      typeof data.detail === 'string'
    ) {
      return data.detail
    }
  } catch {
    // Use generic HTTP error.
  }

  return `Request failed (HTTP ${response.status}).`
}

export async function checkBackendHealth(
  signal?: AbortSignal,
): Promise<boolean> {
  try {
    const response = await fetch(
      `${API_BASE_URL}/health`,
      {
        method: 'GET',
        cache: 'no-store',
        signal,
      },
    )

    return response.ok
  } catch {
    return false
  }
}

export async function executeQuery(
  request: QueryRequest,
  signal?: AbortSignal,
): Promise<QueryResponse> {

  const question = request.question.trim()

  if (!question) {
    throw new Error('Enter a question first.')
  }

  if (question.length > 1000) {
    throw new Error(
      'Questions cannot exceed 1000 characters.',
    )
  }

  const response = await fetch(
    `${API_BASE_URL}/query`,
    {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        ...request,
        question,
      }),
      signal,
    },
  )

  if (!response.ok) {
    throw new ApiError(
      await getErrorMessage(response),
      response.status,
    )
  }

  return (await response.json()) as QueryResponse
}

export async function fetchDatabaseSchema(
  signal?: AbortSignal,
): Promise<DatabaseSchema> {

  const response = await fetch(
    `${API_BASE_URL}/schema`,
    {
      method: 'GET',
      cache: 'no-store',
      signal,
    },
  )

  if (!response.ok) {
    throw new ApiError(
      await getErrorMessage(response),
      response.status,
    )
  }

  return (await response.json()) as DatabaseSchema
}
