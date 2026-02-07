import Link from "next/link";

const navItems = [
  { href: "/", label: "Home" },
  { href: "/?section=trending", label: "Trending" },
  { href: "/?section=latest", label: "Latest" },
  { href: "/?section=vip", label: "VIP" },
  { href: "/?section=dubbed", label: "Dubbed" },
];

export function Header() {
  return (
    <header className="sticky top-0 z-50 border-b border-white/10 bg-black/72 backdrop-blur-xl">
      <div className="mx-auto flex w-full max-w-7xl flex-col gap-4 px-4 py-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between gap-4">
          <Link href="/" className="inline-flex items-center gap-2 text-2xl font-extrabold tracking-tight text-white">
            <span className="rounded-md bg-red-600 px-2 py-0.5 text-lg leading-none text-white">D</span>
            <span>
              <span className="text-red-500">DRAMA</span>STREAM
            </span>
          </Link>

          <form action="/search" className="hidden md:block">
            <input
              name="keyword"
              placeholder="Search title, tag, actor"
              className="w-64 rounded-full border border-white/20 bg-zinc-950/90 px-4 py-2 text-sm text-white outline-none transition placeholder:text-zinc-500 focus:border-red-500"
            />
          </form>
        </div>

        <nav className="no-scrollbar flex items-center gap-2 overflow-x-auto pb-1 text-sm">
          {navItems.map((item) => (
            <Link
              key={item.label}
              href={item.href}
              className="shrink-0 rounded-full border border-white/15 bg-white/5 px-4 py-1.5 text-zinc-200 transition hover:border-red-400/60 hover:bg-red-500/12 hover:text-white"
            >
              {item.label}
            </Link>
          ))}
        </nav>
      </div>
    </header>
  );
}
