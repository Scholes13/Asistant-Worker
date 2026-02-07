import { NextRequest, NextResponse } from "next/server";
import { dramaApi } from "@/lib/api";

export async function GET(request: NextRequest) {
  const { searchParams } = new URL(request.url);
  const bookId = searchParams.get("bookId")?.trim();

  if (!bookId) {
    return NextResponse.json({ success: false, error: "bookId is required" }, { status: 400 });
  }

  try {
    const data = await dramaApi.getChapters(bookId);
    return NextResponse.json(data);
  } catch (error) {
    return NextResponse.json(
      { success: false, error: error instanceof Error ? error.message : "Unknown error" },
      { status: 502 }
    );
  }
}
