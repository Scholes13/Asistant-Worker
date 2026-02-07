import { dramaApi } from "@/lib/api";
import { Header } from "@/components/layout/header";
import { HeroBanner } from "@/components/hero/hero-banner";
import { RowSection } from "@/components/rows/row-section";

export default async function Home() {
  const [trending, latest, vipBooks, dubbed] = await Promise.all([
    dramaApi.getPopular("trending"),
    dramaApi.getLatest(1, 20),
    dramaApi.getVipBooks(),
    dramaApi.getDubbed(1, 15),
  ]);

  const heroDrama = trending.data?.[0] ?? latest.data?.[0] ?? vipBooks[0];

  return (
    <div className="cinema-grid min-h-screen">
      <Header />
      <main className="mx-auto flex w-full max-w-7xl flex-col gap-12 px-4 pb-20 pt-8 sm:px-6 lg:px-8">
        {heroDrama ? <HeroBanner drama={heroDrama} /> : null}

        <RowSection id="trending" title="Trending Now" dramas={trending.data ?? []} />
        <RowSection id="latest" title="Just Released" dramas={latest.data ?? []} />
        <RowSection id="vip" title="VIP Picks" dramas={vipBooks ?? []} />
        <RowSection id="dubbed" title="Dubbed Hits" dramas={dubbed.data ?? []} />
      </main>
    </div>
  );
}
