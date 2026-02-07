import Link from "next/link";
import { DramaBook } from "@/types/api";
import { SmartImage } from "@/components/media/smart-image";

type DramaCardProps = {
  drama: DramaBook;
  priority?: boolean;
};

export function DramaCard({ drama, priority = false }: DramaCardProps) {
  return (
    <Link
      href={`/drama/${drama.bookId}`}
      className="group block min-w-[170px] max-w-[170px] shrink-0 transition duration-300 hover:-translate-y-1 md:min-w-[190px] md:max-w-[190px]"
    >
      <div className="relative aspect-[2/3] overflow-hidden rounded-xl border border-white/12 bg-zinc-900 shadow-[0_12px_30px_rgba(0,0,0,0.46)] transition duration-300 group-hover:border-red-500/50 group-hover:shadow-[0_22px_48px_rgba(0,0,0,0.72)]">
        <SmartImage
          src={drama.coverWap}
          alt={drama.bookName}
          fill
          priority={priority}
          className="object-cover transition duration-500 group-hover:scale-105"
          sizes="(max-width: 768px) 170px, 190px"
        />
        <div className="absolute inset-0 bg-gradient-to-t from-black via-black/15 to-transparent" />
        <div className="absolute left-3 top-3 rounded-md bg-black/70 px-2 py-1 text-[10px] font-bold uppercase tracking-wide text-red-300">
          {drama.chapterCount} EP
        </div>
      </div>
      <h3 className="mt-3 line-clamp-2 text-sm font-semibold leading-snug text-zinc-100">{drama.bookName}</h3>
      <p className="mt-1 text-xs text-zinc-400">{drama.chapterCount} episodes</p>
    </Link>
  );
}
