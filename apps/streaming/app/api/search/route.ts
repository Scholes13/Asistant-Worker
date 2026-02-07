import { NextRequest, NextResponse } from "next/server";
import { dramaApi } from "@/lib/api";

export async function GET(request: NextRequest) {
  const { searchParams } = new URL(request.url);
  const keyword = searchParams.get("keyword")?.trim() ?? "";

  if (!keyword) {
    return NextResponse.json({ success: true, data: [] });
  }

  try {
    const data = await dramaApi.getSearch(keyword);
    return NextResponse.json(data);
  } catch (error) {
    return NextResponse.json(
      { success: false, error: error instanceof Error ? error.message : "Unknown error" },
      { status: 502 }
    );
  }
}
