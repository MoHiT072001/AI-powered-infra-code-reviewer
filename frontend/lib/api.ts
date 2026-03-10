import axios from "axios";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000/api";

export interface Issue {
  id: string;
  severity: "low" | "medium" | "high" | "critical";
  category: string;
  resource: string;
  description: string;
  recommendation?: string;
}

export interface ScanResult {
  scan_id: string;
  static_issues: Issue[];
  policy_issues: Issue[];
  ai_architecture_issues: { issues: Issue[] };
  ai_cost_issues: { issues: Issue[] };
}

export async function uploadTerraform(files: File[]) {
  const form = new FormData();
  files.forEach((f) => form.append("files", f));
  const res = await axios.post(`${API_BASE}/upload`, form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return res.data as { scan_id: string };
}

export async function triggerScan(input: { terraform_code?: string; scan_id?: string }) {
  const res = await axios.post(`${API_BASE}/scan`, input);
  return res.data as { scan_id: string; status: string };
}

export async function fetchResults(scanId: string) {
  const res = await axios.get(`${API_BASE}/results/${scanId}`);
  return res.data as ScanResult;
}

