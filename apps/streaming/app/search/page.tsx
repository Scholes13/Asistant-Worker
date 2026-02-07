import Link from "next/link";
import { dramaApi } from "@/lib/api";
import { DramaCard } from "@/components/cards/drama-card";

type SearchPageProps = {
  searchParams: { keyword?: string };
};

export default async function SearchPage({ searchParams }: SearchPageProps) {
  const keyword = searchParams.keyword?.trim() ?? "";
  const results = keyword ? await dramaApi.getSearch(keyword) : null;

  return (
    <main className="mx-auto w-full max-w-7xl px-4 pb-16 pt-10 sm:px-6 lg:px-8">
      <Link href="/" className="text-sm text-zinc-400 hover:text-white">
        Back to Home
      </Link>

      <div className="glass-panel mt-6 rounded-2xl p-5 sm:p-6">
        <h1 className="text-2xl font-semibold text-white">Search</h1>
        <p className="mt-2 text-sm text-zinc-400">Find dramas by title or keyword.</p>
        <form action="/search" className="mt-4 flex flex-wrap gap-3">
          <input
            name="keyword"
            defaultValue={keyword}
            placeholder="Search drama titles..."
            className="w-full rounded-full border border-white/20 bg-zinc-950 px-5 py-3 text-sm text-white outline-none transition placeholder:text-zinc-500 focus:border-red-500 sm:max-w-md"
          />
          <button type="submit" className="rounded-full bg-red-500 px-6 py-3 text-sm font-semibold text-white transition hover:bg-red-600">
            Search
          </button>
        </form>
      </div>

      <section className="mt-8">
        {!keyword ? (
          <p className="text-zinc-400">Type a keyword to start searching.</p>
        ) : results?.data?.length ? (
          <div className="grid justify-items-center gap-6 sm:grid-cols-2 sm:justify-items-start lg:grid-cols-4">
            {results.data.map((drama) => (
              <DramaCard key={drama.bookId} drama={drama} />
            ))}
          </div>
        ) : (
          <p className="text-zinc-400">No results for "{keyword}".</p>
        )}
      </section>
    </main>
  );
}
