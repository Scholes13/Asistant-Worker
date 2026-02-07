"use client"

import * as React from "react"
import { Progress } from "@/components/ui/progress"
import { usePathname, useSearchParams } from "next/navigation"

export function ProgressBar() {
  const pathname = usePathname()
  const searchParams = useSearchParams()
  const [progress, setProgress] = React.useState(0)
  const [isVisible, setIsVisible] = React.useState(false)

  React.useEffect(() => {
    // Reset on path change
    setIsVisible(false)
    setProgress(0)
  }, [pathname, searchParams])

  React.useEffect(() => {
    // Intercept clicks on links to show progress
    const handleAnchorClick = (event: MouseEvent) => {
      const anchor = (event.target as HTMLElement).closest('a')
      if (
        anchor &&
        anchor.href &&
        anchor.target !== '_blank' &&
        anchor.href.startsWith(window.location.origin) &&
        anchor.pathname !== window.location.pathname
      ) {
        setIsVisible(true)
        setProgress(10) // Start
        
        // Trickle progress
        const timer = setInterval(() => {
          setProgress((old) => {
            if (old >= 90) {
              clearInterval(timer)
              return 90
            }
            return old + 10 + Math.random() * 10
          })
        }, 300)

        // Cleanup on unmount or navigation complete (handled by other effect)
        return () => clearInterval(timer)
      }
    }

    document.addEventListener('click', handleAnchorClick)
    return () => document.removeEventListener('click', handleAnchorClick)
  }, [])

  if (!isVisible) return null

  return (
    <div className="fixed top-0 left-0 right-0 z-50 h-1">
      <Progress value={progress} className="h-1 w-full rounded-none bg-transparent" indicatorClassName="bg-primary transition-all duration-500 ease-out" />
    </div>
  )
}
