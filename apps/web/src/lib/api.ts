import type {
  ApiErrorBody,
  CoachFeedback,
  Drill,
  ProgressResponse,
  ScenarioId,
  User,
} from "@/lib/types";

export function getApiBaseUrl(): string {
  return process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
}

export class ApiError extends Error {
  code: string;

  constructor(code: string, message: string) {
    super(message);
    this.code = code;
  }
}

function parseError(data: ApiErrorBody, status: number): ApiError {
  if (typeof data.detail === "string") {
    return new ApiError("http_error", data.detail);
  }
  if (data.detail && typeof data.detail === "object") {
    return new ApiError(
      data.detail.code ?? "http_error",
      data.detail.message ?? `Request failed (${status}). Try again.`,
    );
  }
  return new ApiError("http_error", `Request failed (${status}). Check your connection and try again.`);
}

async function request<T>(
  path: string,
  options: RequestInit & { token?: string | null } = {},
): Promise<T> {
  const { token, headers, ...rest } = options;
  const response = await fetch(`${getApiBaseUrl()}${path}`, {
    ...rest,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...headers,
    },
  });

  if (!response.ok) {
    let body: ApiErrorBody = {};
    try {
      body = (await response.json()) as ApiErrorBody;
    } catch {
      /* ignore */
    }
    throw parseError(body, response.status);
  }

  if (response.status === 204) {
    return undefined as T;
  }
  return (await response.json()) as T;
}

export type HealthResponse = {
  status: string;
  service: string;
  coach_model_configured: boolean;
  anthropic_configured?: boolean;
  using_mock_coach?: boolean;
};

export function fetchHealth() {
  return request<HealthResponse>("/api/health", { cache: "no-store" });
}

export function register(email: string, password: string, display_name: string) {
  return request<{ access_token: string; user: User }>("/api/auth/register", {
    method: "POST",
    body: JSON.stringify({ email, password, display_name }),
  });
}

export function login(email: string, password: string) {
  return request<{ access_token: string; user: User }>("/api/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
}

export function getMe(token: string) {
  return request<User>("/api/me", { token });
}

export function deleteMyData(token: string) {
  return request<{ status: string; message: string }>("/api/me/data", {
    method: "DELETE",
    token,
  });
}

export function createSession(
  token: string,
  scenario: ScenarioId,
  custom_context?: string,
) {
  return request<{
    id: string;
    scenario: string;
    custom_context: string | null;
    opening_prompt: string;
    started_at: string;
  }>("/api/sessions", {
    method: "POST",
    token,
    body: JSON.stringify({ scenario, custom_context }),
  });
}

export function submitTurn(token: string, sessionId: string, user_text: string) {
  return request<{ id: string; feedback: CoachFeedback }>(
    `/api/sessions/${sessionId}/turns`,
    {
      method: "POST",
      token,
      body: JSON.stringify({ user_text }),
    },
  );
}

export function endSession(token: string, sessionId: string) {
  return request<{
    session_id: string;
    turn_count: number;
    average_scores: Record<string, number>;
    top_patterns: string[];
    summary: string;
  }>(`/api/sessions/${sessionId}/end`, { method: "POST", token });
}

export function getProgress(token: string) {
  return request<ProgressResponse>("/api/progress", { token });
}

export function generateDrill(token: string, pattern_tag?: string) {
  return request<Drill>("/api/drills/generate", {
    method: "POST",
    token,
    body: JSON.stringify({ pattern_tag }),
  });
}

export function completeDrill(token: string, drillId: string) {
  return request<Drill>(`/api/drills/${drillId}/complete`, {
    method: "POST",
    token,
  });
}
