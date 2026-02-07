"use client";

import { useEffect, useState } from "react";
import { usePathname, useSearchParams } from "next/navigation";
import { Loader2 } from "lucide-react";
import { cn } from "@/lib/utils";

export function GlobalLoading() {
  const pathname = usePathname();
  const searchParams = useSearchParams();
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    // When pathname or searchParams change, we are "done" navigating 
    // from the perspective of this effect, but usually Next.js handles 
    // navigation state. Since Next.js App Router doesn't expose strict
    // route change events like Pages Router, we can simulate a brief
    // loading state or hook into specific navigation actions if needed.
    // However, usually `loading.tsx` at the app root level handles page transitions.
    
    // For a manual feedback effect on click:
    // We'd typically wrap the router.push.
    
    // BUT, for App Router, utilizing the `loading.tsx` file in the dashboard layout
    // is the "Native" way to show loading states during route segments.
    
    // If you specifically want a visual indicator ON TOP of the current content
    // immediately when a link is clicked (before the next page is ready),
    // we can listen for clicks on links.
    
    const handleLinkClick = (e: MouseEvent) => {
      const target = (e.target as HTMLElement).closest('a');
      if (target && target.href && target.href.startsWith(window.location.origin)) {
         // Only show loader if it's a different path
         if (target.pathname !== window.location.pathname) {
             setLoading(true);
         }
      }
    };

    document.addEventListener('click', handleLinkClick);
    
    // Turn off loading when the new path is mounted
    setLoading(false);

    return () => {
      document.removeEventListener('click', handleLinkClick);
    };
  }, [pathname, searchParams]);

  if (!loading) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-background/50 backdrop-blur-sm animate-in fade-in duration-200">
      <div className="flex flex-col items-center gap-2 p-4 bg-card rounded-lg shadow-lg border">
         <Loader2 className="h-8 w-8 animate-spin text-primary" />
         <span className="text-sm font-medium">Navigating...</span>
      </div>
    </div>
  );
}
