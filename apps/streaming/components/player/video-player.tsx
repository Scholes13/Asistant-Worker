"use client";

import { useMemo, useState } from "react";
import { ChapterVideoPath } from "@/types/api";

type VideoPlayerProps = {
  title: string;
  videoPaths: ChapterVideoPath[];
  poster?: string;
};

function pickDefaultQuality(videoPaths: ChapterVideoPath[]) {
  const sorted = [...videoPaths].sort((a, b) => b.quality - a.quality);
  return sorted.find((entry) => entry.quality === 720) ?? sorted[0] ?? null;
}

export function VideoPlayer({ title, videoPaths, poster }: VideoPlayerProps) {
  const defaultPath = useMemo(() => pickDefaultQuality(videoPaths), [videoPaths]);
  const [selectedQuality, setSelectedQuality] = useState<number | null>(defaultPath?.quality ?? null);

  const selectedPath = useMemo(() => {
    if (!selectedQuality) {
      return defaultPath;
    }
    return videoPaths.find((entry) => entry.quality === selectedQuality) ?? defaultPath;
  }, [defaultPath, selectedQuality, videoPaths]);

  if (!selectedPath) {
    return <p className="text-zinc-300">Video source unavailable.</p>;
  }

  return (
    <div className="space-y-4">
      <div className="glass-panel flex flex-wrap items-center justify-between gap-4 rounded-xl px-4 py-3">
        <h1 className="line-clamp-1 text-lg font-semibold text-zinc-100 sm:text-2xl">{title}</h1>
        <div className="flex items-center gap-2">
          <label htmlFor="quality" className="text-sm text-zinc-400">
            Quality
          </label>
          <select
            id="quality"
            value={selectedQuality ?? ""}
            onChange={(event) => setSelectedQuality(Number(event.target.value))}
            className="rounded-md border border-white/20 bg-zinc-900 px-2 py-1 text-sm text-zinc-100"
          >
            {videoPaths
              .slice()
              .sort((a, b) => b.quality - a.quality)
              .map((entry) => (
                <option key={entry.quality} value={entry.quality}>
                  {entry.quality}p
                </option>
              ))}
          </select>
        </div>
      </div>

      <div className="rounded-2xl border border-white/10 bg-black/70 p-2 shadow-[0_22px_55px_rgba(0,0,0,0.62)]">
        <div className="flex min-h-[290px] items-center justify-center rounded-xl bg-black md:min-h-[520px]">
          <video
            controls
            preload="metadata"
            poster={poster}
            src={selectedPath.videoPath}
            className="max-h-[78vh] max-w-full rounded-lg bg-black object-contain"
          />
        </div>
      </div>
    </div>
  );
}
