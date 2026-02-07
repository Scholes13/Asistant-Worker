"use client";

import { useMemo, useState } from "react";
import Image, { ImageProps } from "next/image";

type SmartImageProps = Omit<ImageProps, "src"> & {
  src?: string | null;
  fallbackSrc?: string;
};

export function SmartImage({
  src,
  alt,
  fallbackSrc = "/fallback-poster.svg",
  ...props
}: SmartImageProps) {
  const [isBroken, setIsBroken] = useState(false);
  const normalizedSource = useMemo(() => (src ?? "").trim(), [src]);
  const finalSource = !isBroken && normalizedSource.length > 0 ? normalizedSource : fallbackSrc;

  return <Image {...props} src={finalSource} alt={alt} onError={() => setIsBroken(true)} />;
}
