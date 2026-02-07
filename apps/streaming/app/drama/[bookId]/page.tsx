import Link from "next/link";
import { dramaApi } from "@/lib/api";
import { EpisodeList } from "@/components/episodes/episode-list";
import { SmartImage } from "@/components/media/smart-image";

type DramaDetailPageProps = {
  params: { bookId: string };
};

export default async function DramaDetailPage({ params }: DramaDetailPageProps) {
  const { bookId } = params;
  const [detail, chapters] = await Promise.all([dramaApi.getDetail(bookId), dramaApi.getChapters(bookId)]);

  const drama = detail.data;

  return (
    <main className="mx-auto w-full max-w-6xl px-4 pb-16 pt-10 sm:px-6 lg:px-8">
      <Link href="/" className="text-sm text-zinc-400 hover:text-white">
        Back to Home
      </Link>

      <div className="mt-6 grid gap-8 lg:grid-cols-[320px_1fr]">
        <div className="relative aspect-[2/3] overflow-hidden rounded-2xl border border-white/10 bg-zinc-900 shadow-[0_20px_48px_rgba(0,0,0,0.58)]">
          <SmartImage src={drama.coverWap} alt={drama.bookName} fill className="object-cover" sizes="320px" />
          <div className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/80 to-transparent px-4 pb-4 pt-10">
            <p className="text-xs uppercase tracking-[0.2em] text-zinc-300">Dramastream</p>
          </div>
        </div>

        <div className="glass-panel rounded-2xl p-6 sm:p-8">
          <h1 className="text-3xl font-bold text-white sm:text-4xl">{drama.bookName}</h1>
          <p className="mt-4 text-sm leading-relaxed text-zinc-300">{drama.introduction}</p>
          <div className="mt-5 flex flex-wrap gap-2">
            {(drama.tags ?? []).slice(0, 6).map((tag) => (
              <span key={tag} className="rounded-full border border-white/10 bg-zinc-900/70 px-3 py-1 text-xs text-zinc-300">
                {tag}
              </span>
            ))}
          </div>
          <div className="mt-4 flex flex-wrap gap-6 text-sm text-zinc-400">
            <span>{drama.chapterCount} episodes</span>
            {drama.rankVo?.hotCode ? <span>{drama.rankVo.hotCode} viewers</span> : null}
          </div>
        </div>
      </div>

      <section className="mt-10">
        <h2 className="mb-4 text-xl font-semibold text-white">Episodes</h2>
        <EpisodeList bookId={bookId} chapters={chapters.data ?? []} />
      </section>
    </main>
  );
}
