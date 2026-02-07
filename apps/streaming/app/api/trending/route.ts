import { NextResponse } from "next/server";
import { dramaApi } from "@/lib/api";

export async function GET() {
  try {
    const data = await dramaApi.getPopular("trending");
    return NextResponse.json(data);
  } catch (error) {
    return NextResponse.json(
      { success: false, error: error instanceof Error ? error.message : "Unknown error" },
      { status: 502 }
    );
  }
}
