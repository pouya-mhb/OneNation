import { useQuery } from '@tanstack/react-query'
import { health, info, readiness } from '../services/api'
import { usePreferences } from '../stores/preferences'

export function useStatus() {
  const refetchInterval = usePreferences((s) => s.seconds) * 1000
  const options = { refetchInterval, retry: false }
  const api = useQuery({ ...options, queryKey: ['health'], queryFn: health })
  const ready = useQuery({ ...options, queryKey: ['ready'], queryFn: readiness })
  const system = useQuery({ ...options, queryKey: ['info'], queryFn: info })
  const queries = [api, ready, system]
  return {
    api,
    ready,
    system,
    checking: queries.some((q) => q.isFetching),
    checked: Math.max(...queries.flatMap((q) => [q.dataUpdatedAt, q.errorUpdatedAt])),
    refresh: () => Promise.all(queries.map((q) => q.refetch())),
  }
}
export type Status = ReturnType<typeof useStatus>
