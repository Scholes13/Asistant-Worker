# Dramastream Public Streaming Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a public, Netflix-style streaming website that consumes Dramabox APIs for trending/latest/vip/dubbed/detail/chapters and plays video streams from chapter `videoPath` URLs.

**Architecture:** Next.js App Router UI with client-side pages and a small server-side proxy layer under `app/api` to handle CORS, caching, and API key indirection. Cache responses via Next.js fetch revalidation to avoid extra infrastructure. Video player uses native `<video>` with direct MP4 URLs.

**Tech Stack:** Next.js 14 (App Router), TypeScript, Tailwind CSS, lucide-react, clsx/tailwind-merge.

---

### Task 1: Add Dramabox API client utilities

**Files:**
- Create: `apps/streaming/lib/dramabox/types.ts`
- Create: `apps/streaming/lib/dramabox/client.ts`
- Create: `apps/streaming/lib/dramabox/__tests__/client.test.ts`

**Step 1: Write the failing test**

```ts
import { buildDramaboxUrl } from "../client";

test("buildDramaboxUrl builds full URLs", () => {
  expect(buildDramaboxUrl("/api/popular", { type: "trending" })).toBe(
    "https://dramabox.bagahproject.dev/api/popular?type=trending"
  );
});
```

**Step 2: Run test to verify it fails**

Run: `cd apps/streaming && npx vitest run lib/dramabox/__tests__/client.test.ts`
Expected: FAIL with "Cannot find module" or "buildDramaboxUrl is not defined"

**Step 3: Write minimal implementation**

```ts
const DRAMABOX_BASE = "https://dramabox.bagahproject.dev";

export function buildDramaboxUrl(path: string, params?: Record<string, string | number>) {
  const url = new URL(path, DRAMABOX_BASE);
  if (params) {
    Object.entries(params).forEach(([key, value]) => {
      url.searchParams.set(key, String(value));
    });
  }
  return url.toString();
}
```

**Step 4: Run test to verify it passes**

Run: `cd apps/streaming && npx vitest run lib/dramabox/__tests__/client.test.ts`
Expected: PASS

**Step 5: Commit**

```bash
git add apps/streaming/lib/dramabox/types.ts apps/streaming/lib/dramabox/client.ts apps/streaming/lib/dramabox/__tests__/client.test.ts
git commit -m "feat: add dramabox api client utilities"
```

---

### Task 2: Add API proxy routes (server-side)

**Files:**
- Create: `apps/streaming/app/api/trending/route.ts`
- Create: `apps/streaming/app/api/latest/route.ts`
- Create: `apps/streaming/app/api/vip/route.ts`
- Create: `apps/streaming/app/api/dubbed/route.ts`
- Create: `apps/streaming/app/api/search/route.ts`
- Create: `apps/streaming/app/api/detail/route.ts`
- Create: `apps/streaming/app/api/chapters/route.ts`
- Modify: `apps/streaming/lib/dramabox/client.ts`

**Step 1: Write the failing test**

```ts
import { buildDramaboxUrl } from "../client";

test("buildDramaboxUrl handles query params", () => {
  expect(buildDramaboxUrl("/api/latest", { page: 2 })).toContain("page=2");
});
```

**Step 2: Run test to verify it fails**

Run: `cd apps/streaming && npx vitest run lib/dramabox/__tests__/client.test.ts`
Expected: FAIL if helper not updated to handle numeric params

**Step 3: Write minimal implementation**

```ts
export async function fetchDramabox(path: string, params?: Record<string, string | number>, revalidate = 300) {
  const url = buildDramaboxUrl(path, params);
  const res = await fetch(url, { next: { revalidate } });
  if (!res.ok) {
    throw new Error(`Dramabox request failed: ${res.status}`);
  }
  return res.json();
}
```

**Step 4: Run test to verify it passes**

Run: `cd apps/streaming && npx vitest run lib/dramabox/__tests__/client.test.ts`
Expected: PASS

**Step 5: Commit**

```bash
git add apps/streaming/app/api apps/streaming/lib/dramabox/client.ts apps/streaming/lib/dramabox/__tests__/client.test.ts
git commit -m "feat: add api proxy routes for dramabox"
```

---

### Task 3: Build UI primitives (header, hero, row, card)

**Files:**
- Create: `apps/streaming/components/layout/Header.tsx`
- Create: `apps/streaming/components/hero/Hero.tsx`
- Create: `apps/streaming/components/rows/RowSection.tsx`
- Create: `apps/streaming/components/cards/DramaCard.tsx`
- Modify: `apps/streaming/app/globals.css`

**Step 1: Write the failing test**

```ts
import { buildDramaboxUrl } from "../../lib/dramabox/client";

test("buildDramaboxUrl keeps base url", () => {
  expect(buildDramaboxUrl("/api/vip")).toContain("dramabox.bagahproject.dev");
});
```

**Step 2: Run test to verify it fails**

Run: `cd apps/streaming && npx vitest run lib/dramabox/__tests__/client.test.ts`
Expected: PASS (this task is UI; test ensures utilities stay stable)

**Step 3: Write minimal implementation**

Implement Netflix/Prime style layout with:
- Sticky header with logo + nav + search icon
- Hero with background image overlay + title + action buttons
- Horizontal row sections with snap scrolling
- Drama cards with hover scale/shadow and title/year metadata

**Step 4: Run test to verify it passes**

Run: `cd apps/streaming && npx vitest run lib/dramabox/__tests__/client.test.ts`
Expected: PASS

**Step 5: Commit**

```bash
git add apps/streaming/components apps/streaming/app/globals.css
git commit -m "feat: add netflix-style ui primitives"
```

---

### Task 4: Build homepage with sections

**Files:**
- Modify: `apps/streaming/app/page.tsx`
- Create: `apps/streaming/lib/dramabox/queries.ts`

**Step 1: Write the failing test**

```ts
import { getTrending } from "../queries";

test("getTrending uses popular endpoint", () => {
  expect(getTrending()).resolves.toBeDefined();
});
```

**Step 2: Run test to verify it fails**

Run: `cd apps/streaming && npx vitest run lib/dramabox/__tests__/queries.test.ts`
Expected: FAIL with "Cannot find module" or missing function

**Step 3: Write minimal implementation**

Create query wrappers that call the API proxy routes from the server side and return typed results. Compose homepage sections:
- Hero: first trending item
- Row: Trending
- Row: Latest (page 1)
- Row: VIP
- Row: Dubbed (page 1, size 15)

**Step 4: Run test to verify it passes**

Run: `cd apps/streaming && npx vitest run lib/dramabox/__tests__/queries.test.ts`
Expected: PASS (mock network fetch or minimal stub)

**Step 5: Commit**

```bash
git add apps/streaming/app/page.tsx apps/streaming/lib/dramabox/queries.ts apps/streaming/lib/dramabox/__tests__/queries.test.ts
git commit -m "feat: build homepage sections"
```

---

### Task 5: Build detail page and episode list

**Files:**
- Create: `apps/streaming/app/drama/[bookId]/page.tsx`
- Create: `apps/streaming/components/episodes/EpisodeList.tsx`

**Step 1: Write the failing test**

```ts
import { buildDramaboxUrl } from "../../lib/dramabox/client";

test("buildDramaboxUrl supports detail endpoint", () => {
  expect(buildDramaboxUrl("/api/detail", { bookId: "123" })).toContain("bookId=123");
});
```

**Step 2: Run test to verify it fails**

Run: `cd apps/streaming && npx vitest run lib/dramabox/__tests__/client.test.ts`
Expected: PASS

**Step 3: Write minimal implementation**

Detail page includes:
- Cover image, title, tags, introduction
- Episode list with charge/free indicator
- Episode card CTA to watch

**Step 4: Run test to verify it passes**

Run: `cd apps/streaming && npx vitest run lib/dramabox/__tests__/client.test.ts`
Expected: PASS

**Step 5: Commit**

```bash
git add apps/streaming/app/drama/[bookId]/page.tsx apps/streaming/components/episodes/EpisodeList.tsx
git commit -m "feat: add drama detail page"
```

---

### Task 6: Build watch page with video player

**Files:**
- Create: `apps/streaming/app/watch/[chapterId]/page.tsx`
- Create: `apps/streaming/components/player/VideoPlayer.tsx`

**Step 1: Write the failing test**

```ts
import { pickDefaultQuality } from "../../components/player/VideoPlayer";

test("pickDefaultQuality chooses 720p when available", () => {
  expect(pickDefaultQuality([1080, 720, 540])).toBe(720);
});
```

**Step 2: Run test to verify it fails**

Run: `cd apps/streaming && npx vitest run components/player/VideoPlayer.test.ts`
Expected: FAIL with missing function

**Step 3: Write minimal implementation**

Player page:
- Fetch chapters for the parent drama
- Map chapterId to videoPath list
- Render native `<video>` with controls and selectable quality

**Step 4: Run test to verify it passes**

Run: `cd apps/streaming && npx vitest run components/player/VideoPlayer.test.ts`
Expected: PASS

**Step 5: Commit**

```bash
git add apps/streaming/app/watch/[chapterId]/page.tsx apps/streaming/components/player/VideoPlayer.tsx components/player/VideoPlayer.test.ts
git commit -m "feat: add video watch page"
```

---

### Task 7: Search page and results grid

**Files:**
- Create: `apps/streaming/app/search/page.tsx`
- Create: `apps/streaming/components/search/SearchBar.tsx`

**Step 1: Write the failing test**

```ts
import { buildSearchUrl } from "../../lib/dramabox/queries";

test("buildSearchUrl encodes keywords", () => {
  expect(buildSearchUrl("love story")).toContain("keyword=love%20story");
});
```

**Step 2: Run test to verify it fails**

Run: `cd apps/streaming && npx vitest run lib/dramabox/__tests__/queries.test.ts`
Expected: FAIL with missing function

**Step 3: Write minimal implementation**

Search page:
- Search input at top
- Results grid with cards
- Empty state and loading state

**Step 4: Run test to verify it passes**

Run: `cd apps/streaming && npx vitest run lib/dramabox/__tests__/queries.test.ts`
Expected: PASS

**Step 5: Commit**

```bash
git add apps/streaming/app/search/page.tsx apps/streaming/components/search/SearchBar.tsx apps/streaming/lib/dramabox/queries.ts
git commit -m "feat: add search page"
```

---

### Task 8: Manual verification checklist

**Files:**
- Modify: `docs/RUNNING_GUIDE.md` (optional)

**Step 1: Run the dev server**

Run: `cd apps/streaming && npm install && npm run dev -- --port 3001`
Expected: Server starts on `http://localhost:3001`

**Step 2: Verify endpoints**

Open in browser:
- `http://localhost:3001/api/trending`
- `http://localhost:3001/api/latest?page=1`
- `http://localhost:3001/api/detail?bookId=42000004347`
- `http://localhost:3001/api/chapters?bookId=42000004347`

**Step 3: Verify UI**

- Homepage loads with hero and row sections
- Detail page renders episode list
- Watch page plays MP4 stream
- Search page returns results for `love`

**Step 4: Commit**

```bash
git add docs/RUNNING_GUIDE.md
git commit -m "docs: add streaming ui dev steps"
```

---

## Notes

- No Supabase required (public streaming only).
- Cache tuning can be done via `revalidate` values in `fetchDramabox`.
- If CORS issues appear, keep all API calls server-side via Next.js routes.
