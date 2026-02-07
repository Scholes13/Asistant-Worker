import type { Metadata } from 'next'
import { Inter } from 'next/font/google'
import './globals.css'
import { Providers } from '@/components/providers'
import { Toaster } from '@/components/ui/toaster'
import { ProgressBar } from '@/components/progress-bar'

const inter = Inter({ subsets: ['latin'] })

export const metadata: Metadata = {
  title: 'Moviestream - Video Mirror & Download',
  description: 'Auto-download videos and mirror Telegram channels',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className={inter.className}>
        <Providers>
          <ProgressBar />
          {children}
          <Toaster />
        </Providers>
      </body>
    </html>
  )
}
