export type TestKind = "riasec" | "bigfive" | "clusters";

export interface TestState {
  label: string;
  status: "not_started" | "draft" | "completed";
  answered: number;
  completed: boolean;
  completed_at: string | null;
}

export interface UserState {
  user: {
    id: number;
    email: string;
    name: string;
    picture: string | null;
    is_demo: boolean;
    consented: boolean;
    birth_year: number | null;
  };
  profile: {
    nickname: string;
    school_name: string;
    school_type: "SMA" | "SMK" | "MA";
    track: string;
    province: string;
    kelas: string;
    grades: Record<string, number>;
    completed: boolean;
  };
  tests: Record<TestKind, TestState>;
  next_step: string;
}

export interface ProgramCard {
  slug: string;
  name: string;
  jenjang: string;
  faculty: string;
  rumpun: string;
  description: string;
  course_count: number;
  career_prospects: string[];
  data_confidence: string;
}

export interface SemesterGroup {
  semester: number;
  courses: { name: string; credits: number; cluster: string | null; cluster_name: string }[];
}

export interface ProgramDetail {
  slug: string;
  name: string;
  jenjang: string;
  faculty: string;
  rumpun: string;
  description: string;
  career_prospects: string[];
  accreditation: string | null;
  official_url: string | null;
  riasec: Record<string, number>;
  riasec_detail: { key: string; name: string; description: string; value: number }[];
  personality: Record<string, number>;
  relevant_subjects: { subject: string; weight: number }[];
  required_tracks: string[];
  smk_jurusan: string[];
  cluster_weights: Record<string, number>;
  semesters: SemesterGroup[];
  admissions: {
    year: number;
    jalur: string;
    capacity: number | null;
    applicants: number | null;
    ratio: number | null;
    notes: string;
    is_illustrative: boolean;
  }[];
  data_updated_at: string;
  data_confidence: string;
  is_illustrative: boolean;
}

export interface ComponentScore {
  label: string;
  score: number | null;
  weight: number;
  available: boolean;
}

export interface RecommendationItem {
  program: {
    slug: string;
    name: string;
    jenjang: string;
    faculty: string;
    rumpun: string;
    description: string;
    career_prospects: string[];
    data_confidence: string;
  };
  score: number;
  percent: number;
  components: Record<string, ComponentScore>;
  reasons: (string | { kind: string; text: string })[];
  eligible: boolean;
  eligibility_note: string;
  data_notes: string[];
  coverage: { academic: number; coursework: number };
}

export interface Recommendation {
  id: number;
  created_at: string;
  weights: Record<string, number>;
  total_programs: number;
  items: RecommendationItem[];
  missing_tests: string[];
  share_token: string | null;
}

export interface TestPayload {
  kind: TestKind;
  title: string;
  subtitle: string;
  description: string;
  scale: { value: number; label: string }[];
  items: {
    id: string;
    text: string;
    description?: string;
    examples?: string[];
    dim?: string;
    trait?: string;
  }[];
  groups?: Record<string, { name: string; description: string }>;
  answers: Record<string, number>;
  status: string;
  completed: boolean;
  scores?: Record<string, unknown>;
}
