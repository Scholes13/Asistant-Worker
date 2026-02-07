import { DramaBook } from "@/types/api";
import { DramaCard } from "@/components/cards/drama-card";

type RowSectionProps = {
  id?: string;
  title: string;
  dramas: DramaBook[];
};

export function RowSection({ id, title, dramas }: RowSectionProps) {
  if (!dramas.length) {
    return null;
  }

  return (
    <section id={id} className="space-y-4">
      <div className="flex items-end justify-between gap-4">
        <div>
          <h2 className="text-xl font-semibold text-zinc-100 sm:text-2xl">{title}</h2>
          <p className="mt-1 text-xs uppercase tracking-[0.16em] text-zinc-500">Top picks curated for tonight</p>
        </div>
      </div>
      <div className="no-scrollbar flex gap-4 overflow-x-auto pb-3">
        {dramas.map((drama, index) => (
          <DramaCard key={`${title}-${drama.bookId}-${index}`} drama={drama} priority={index < 5} />
        ))}
      </div>
    </section>
  );
}
