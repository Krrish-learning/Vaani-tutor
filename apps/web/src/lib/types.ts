export type Scores = {
  clarity: number;
  structure: number;
  brevity: number;
  confidence: number;
};

export type CoachFeedback = {
  reply: string;
  top_fix: string;
  better: string;
  scores: Scores;
  fillers: string[];
  patterns: string[];
};

export type User = {
  id: string;
  email: string;
  display_name: string;
};

export type ChatMessage = {
  id: string;
  role: "coach" | "user";
  text: string;
  feedback?: CoachFeedback;
};

export type PracticeState = "idle" | "listening" | "thinking" | "speaking" | "error";

export type ScenarioId =
  | "interview"
  | "explain_project"
  | "ask_for_raise"
  | "free_talk"
  | "custom";

export type ProgressResponse = {
  streak_days: number;
  score_trends: Array<{
    date: string;
    clarity: number;
    structure: number;
    brevity: number;
    confidence: number;
  }>;
  top_patterns: Array<{
    tag: string;
    count: number;
    recent_count_7d: number;
    trend: string;
  }>;
};

export type Drill = {
  id: string;
  pattern_tag: string;
  prompt_text: string;
  created_at: string;
  completed_at: string | null;
};

export type ApiErrorBody = {
  detail?: { code?: string; message?: string } | string;
};
