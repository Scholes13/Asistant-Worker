import Link from "next/link";
import { DramaBook } from "@/types/api";
import { SmartImage } from "@/components/media/smart-image";

type HeroBannerProps = {
  drama: DramaBook;
};

export function HeroBanner({ drama }: HeroBannerProps) {
  return (
    <section className="relative overflow-hidden rounded-3xl border border-white/10 shadow-[0_24px_70px_rgba(0,0,0,0.58)]">
      <div className="absolute inset-0">
        <SmartImage
          src={drama.coverWap}
          alt={drama.bookName}
          fill
          priority
          className="object-cover"
          sizes="(max-width: 1024px) 100vw, 1200px"
        />
      </div>
      <div className="absolute inset-0 bg-gradient-to-r from-black via-black/78 to-black/35" />
      <div className="absolute inset-0 bg-gradient-to-t from-black via-black/30 to-transparent" />

      <div className="relative z-10 px-6 py-12 sm:px-10 sm:py-16 lg:py-20">
        <p className="mb-4 inline-flex rounded-full border border-white/20 bg-red-600/90 px-3 py-1 text-xs font-semibold uppercase tracking-[0.2em] text-white">
          Featured
        </p>
        <h1 className="max-w-3xl text-3xl font-black leading-tight text-white sm:text-5xl lg:text-6xl">{drama.bookName}</h1>
        <p className="mt-5 max-w-2xl text-sm leading-relaxed text-zinc-200 sm:text-base">{drama.introduction}</p>
        <div className="mt-7 flex flex-wrap gap-2">
          {(drama.tags ?? []).slice(0, 4).map((tag) => (
            <span key={tag} className="rounded-full border border-white/20 bg-black/35 px-3 py-1 text-xs text-zinc-200">
              {tag}
            </span>
          ))}
        </div>
        <div className="mt-8 flex flex-wrap gap-3">
          <Link
            href={`/drama/${drama.bookId}`}
            className="rounded-full bg-white px-5 py-2 text-sm font-semibold text-black transition hover:bg-zinc-100"
          >
            Watch Now
          </Link>
          <Link
            href={`/drama/${drama.bookId}`}
            className="rounded-full border border-white/35 bg-white/10 px-5 py-2 text-sm font-semibold text-white transition hover:bg-white/20"
          >
            More Info
          </Link>
        </div>
      </div>
    </section>
  );
}
