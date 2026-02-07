import Link from "next/link";
import { DramaChapter } from "@/types/api";

type EpisodeListProps = {
  bookId: string;
  chapters: DramaChapter[];
};

export function EpisodeList({ bookId, chapters }: EpisodeListProps) {
  if (!chapters.length) {
    return <p className="text-zinc-400">No episodes found.</p>;
  }

  return (
    <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
      {chapters.map((chapter) => (
        <Link
          key={chapter.chapterId}
          href={`/watch/${bookId}/${chapter.chapterId}`}
          className="group rounded-xl border border-white/10 bg-zinc-900/80 p-4 transition hover:-translate-y-0.5 hover:border-red-500/65 hover:bg-zinc-800"
        >
          <div className="flex items-center justify-between gap-3">
            <p className="font-medium text-zinc-100">{chapter.chapterName ?? `EP ${chapter.chapterIndex + 1}`}</p>
            {chapter.isCharge === 1 ? (
              <span className="rounded-full bg-amber-400/20 px-2 py-0.5 text-xs font-semibold text-amber-300">VIP</span>
            ) : (
              <span className="rounded-full bg-emerald-400/20 px-2 py-0.5 text-xs font-semibold text-emerald-300">Free</span>
            )}
          </div>
          <p className="mt-2 text-sm text-zinc-400">Play this episode now</p>
        </Link>
      ))}
    </div>
  );
}
