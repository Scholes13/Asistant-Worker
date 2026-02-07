export interface TagV3 {
  tagId: number;
  tagName: string;
  tagEnName?: string;
}

export interface DramaBook {
  bookId: string;
  bookName: string;
  coverWap: string;
  chapterCount: number;
  introduction: string;
  protagonist?: string;
  author?: string;
  tags: string[];
  tagV3s?: TagV3[];
  inLibraryCount?: number;
  rankVo?: {
    hotCode?: string;
    sort?: number;
  };
  [key: string]: unknown;
}

export interface DramaSection {
  columnId: number;
  title: string;
  subTitle: string;
  style: string;
  bookList: DramaBook[];
}

export interface ApiResponse<T> {
  success: boolean;
  data: T;
  meta?: {
    total?: number;
    page?: number;
    timestamp?: string;
    [key: string]: unknown;
  };
}

export interface PaginatedParams {
  page?: number;
  pageSize?: number;
}

export interface DramaDetail extends DramaBook {
  [key: string]: unknown;
}

export interface ChapterVideoPath {
  quality: number;
  videoPath: string;
  isDefault?: number;
  isVipEquity?: number;
}

export interface ChapterCdn {
  cdnDomain: string;
  isDefault: number;
  videoPathList: ChapterVideoPath[];
}

export interface DramaChapter {
  chapterId: string;
  chapterIndex: number;
  chapterName?: string;
  isCharge: number;
  isPay?: number;
  cdnList?: ChapterCdn[];
  chapterSizeVoList?: Array<{
    quality: number;
    size: number;
  }>;
  chapterImg?: string;
  chargeChapter?: boolean;
}
