
import { useEffect, useRef, useState } from 'react'

import { ApiError, executeQuery } from '@/lib/api'

import type {
  QueryMode,
  QueryResponse,
} from '@/types/api'

export function useQuery(
  initialResult: QueryResponse | null = null,
  onComplete?: (result: QueryResponse) => void,
) {

  const [result, setResult] =
    useState<QueryResponse | null>(initialResult)

  const [loading, setLoading] =
    useState(false)

  const [error, setError] =
    useState<string | null>(null)

  const controllerRef =
    useRef<AbortController | null>(null)

  useEffect(() => {

    return () => {

      controllerRef.current?.abort()
      controllerRef.current = null

    }

  }, [])

  async function runQuery(
    question: string,
    mode: QueryMode,
    allowFallback = true,
  ) {

    if (controllerRef.current) {
      return
    }

    const cleanedQuestion = question.trim()

    if (!cleanedQuestion) {

      setError('Enter a question first.')
      return

    }

    if (cleanedQuestion.length > 1000) {

      setError(
        'Questions cannot exceed 1000 characters.',
      )

      return

    }

    const controller = new AbortController()

    controllerRef.current = controller

    setLoading(true)
    setError(null)
    setResult(null)

    try {

      const response = await executeQuery(
        {
          question: cleanedQuestion,
          mode,
          allow_fallback: allowFallback,
        },
        controller.signal,
      )

      if (
        !controller.signal.aborted &&
        controllerRef.current === controller
      ) {

        setResult(response)

        // Save accepted responses to query history.
        onComplete?.(response)

      }

    } catch (err: unknown) {

      if (
        controller.signal.aborted ||
        controllerRef.current !== controller
      ) {
        return
      }

      if (err instanceof ApiError) {

        setError(err.message)

      } else if (err instanceof TypeError) {

        setError(
          'Unable to reach the backend. Check your connection.',
        )

      } else if (err instanceof Error) {

        setError(err.message)

      } else {

        setError('An unexpected error occurred.')

      }

    } finally {

      if (controllerRef.current === controller) {

        controllerRef.current = null
        setLoading(false)

      }

    }
  }

  function cancelQuery() {

    controllerRef.current?.abort()
    controllerRef.current = null

    setLoading(false)
    setError('Request cancelled.')

  }

  function clearQuery() {

    controllerRef.current?.abort()
    controllerRef.current = null

    setResult(null)
    setError(null)
    setLoading(false)

  }

  return {
    result,
    loading,
    error,
    runQuery,
    cancelQuery,
    clearQuery,
  }
}
