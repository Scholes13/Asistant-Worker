'use client'

import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { useState } from 'react'

export function Providers({ children }: { children: React.ReactNode }) {
  const [queryClient] = useState(
    () =>
      new QueryClient({
        defaultOptions: {
          queries: {
            staleTime: 5 * 60 * 1000, // 5 minutes - data dianggap fresh selama 5 menit
            gcTime: 10 * 60 * 1000, // 10 minutes - cache disimpan selama 10 menit
            refetchOnWindowFocus: false,
            refetchOnMount: false, // Tidak refetch saat component mount jika data masih fresh
            refetchOnReconnect: false,
            retry: 1,
          },
        },
      })
  )

  return (
    <QueryClientProvider client={queryClient}>
      {children}
    </QueryClientProvider>
  )
}
