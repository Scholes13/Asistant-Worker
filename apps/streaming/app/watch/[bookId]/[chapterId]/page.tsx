import Link from "next/link";
import { dramaApi } from "@/lib/api";
import { VideoPlayer } from "@/components/player/video-player";

type WatchPageProps = {
  params: { bookId: string; chapterId: string };
};

export default async function WatchPage({ params }: WatchPageProps) {
  const { bookId, chapterId } = params;
  const chapters = await dramaApi.getChapters(bookId);
  const chapter = chapters.data?.find((item) => item.chapterId === chapterId);

  if (!chapter) {
    return (
      <main className="mx-auto w-full max-w-6xl px-4 pb-16 pt-10 sm:px-6 lg:px-8">
        <Link href={`/drama/${bookId}`} className="text-sm text-zinc-400 hover:text-white">
          Back to Episodes
        </Link>
        <p className="mt-6 text-zinc-300">Episode not found.</p>
      </main>
    );
  }

  const defaultCdn = chapter.cdnList?.find((cdn) => cdn.isDefault === 1) ?? chapter.cdnList?.[0];
  const videoPaths = defaultCdn?.videoPathList ?? [];

  return (
    <main className="mx-auto w-full max-w-6xl px-4 pb-16 pt-10 sm:px-6 lg:px-8">
      <Link href={`/drama/${bookId}`} className="text-sm text-zinc-400 hover:text-white">
        Back to Episodes
      </Link>

      <div className="mt-6">
        <VideoPlayer
          title={chapter.chapterName ?? `Episode ${chapter.chapterIndex + 1}`}
          videoPaths={videoPaths}
          poster={chapter.chapterImg}
        />
      </div>
    </main>
  );
}
