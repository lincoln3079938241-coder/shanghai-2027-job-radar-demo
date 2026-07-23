const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || process.env.PUBLIC_API_BASE_URL || "http://127.0.0.1:8000";

export type Company = {
  id: number;
  company_name_cn: string;
  industry?: string;
  company_type?: string;
  careers_url?: string;
  campus_url?: string;
  monitoring_status: string;
  has_shanghai_office: boolean;
  last_checked_at?: string;
};

export type Source = {
  id: number;
  source_name: string;
  source_type: string;
  official_level: number;
  enabled: boolean;
  last_checked_at?: string;
  last_success_at?: string;
  last_error?: string;
  reliability_score: number;
};

export type Job = {
  id: number;
  job_title: string;
  job_category: string;
  locations_raw?: string;
  location_city?: string;
  deadline?: string;
  status: string;
  graduation_year?: number;
  verification_status: string;
  match_score: number;
  match_explanation?: string;
  application_url?: string;
  job_description?: string;
  job_requirements?: string;
  is_demo: boolean;
  company?: Company;
  source?: Source;
};

export async function apiGet<T>(path: string, fallback: T): Promise<T> {
  try {
    const res = await fetch(`${API_BASE}${path}`, { cache: "no-store" });
    if (!res.ok) return fallback;
    return (await res.json()) as T;
  } catch {
    return fallback;
  }
}
