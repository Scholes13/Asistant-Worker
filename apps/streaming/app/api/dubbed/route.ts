import { NextRequest, NextResponse } from "next/server";
import { dramaApi } from "@/lib/api";

export async function GET(request: NextRequest) {
  const { searchParams } = new URL(request.url);
  const page = Number(searchParams.get("page") ?? "1");
  const pageSize = Number(searchParams.get("pageSize") ?? "15");

  try {
    const data = await dramaApi.getDubbed(page, pageSize);
    return NextResponse.json(data);
  } catch (error) {
    return NextResponse.json(
      { success: false, error: error instanceof Error ? error.message : "Unknown error" },
      { status: 502 }
    );
  }
}
