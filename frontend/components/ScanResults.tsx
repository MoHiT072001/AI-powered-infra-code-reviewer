"use client";

import { useEffect, useState } from "react";
import { Badge } from "./ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "./ui/card";
import { Button } from "./ui/button";
import type { Issue, ScanResult } from "@/lib/api";
import { fetchResults } from "@/lib/api";

interface Props {
  scanId: string | null;
}

export function ScanResults({ scanId }: Props) {
  const [result, setResult] = useState<ScanResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!scanId) return;
    setResult(null);
    setError(null);
    setLoading(true);

    let cancelled = false;

    async function poll() {
      try {
        const res = await fetchResults(scanId);
        if (!cancelled) {
          setResult(res);
          setLoading(false);
        }
      } catch (e: any) {
        if (e?.response?.status === 404) {
          setTimeout(poll, 1500);
          return;
        }
        if (!cancelled) {
          setError(e?.message ?? "Failed to fetch results");
          setLoading(false);
        }
      }
    }

    poll();
    return () => {
      cancelled = true;
    };
  }, [scanId]);

  function renderSection(title: string, issues: Issue[]) {
    return (
      <Card>
        <CardHeader className="flex items-center justify-between">
          <CardTitle>{title}</CardTitle>
          <span className="text-xs text-muted-foreground">{issues.length} findings</span>
        </CardHeader>
        <CardContent className="space-y-3">
          {issues.length === 0 && (
            <div className="text-xs text-muted-foreground">No issues reported in this category.</div>
          )}
          {issues.map((issue) => (
            <div key={`${title}-${issue.id}-${issue.resource}`} className="rounded-md border border-border/60 bg-secondary/40 p-3">
              <div className="flex items-center justify-between gap-2">
                <div className="text-xs font-semibold">{issue.id}</div>
                <Badge severity={issue.severity}>{issue.severity.toUpperCase()}</Badge>
              </div>
              <div className="mt-1 text-xs text-muted-foreground">
                <span className="font-medium text-foreground/80">{issue.resource}</span> — {issue.description}
              </div>
              {issue.recommendation && (
                <div className="mt-1 text-xs text-foreground/80">
                  <span className="font-semibold">Recommendation:</span> {issue.recommendation}
                </div>
              )}
            </div>
          ))}
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="mt-10 space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold tracking-tight">Scan Results</h2>
          <p className="text-xs text-muted-foreground">
            Static validation, policy enforcement, graph analysis, and Groq-powered reasoning.
          </p>
        </div>
        {scanId && (
          <div className="flex items-center gap-2">
            <Badge className="text-[10px]">Scan ID: {scanId}</Badge>
            {loading && <span className="text-xs text-muted-foreground">Running analysis...</span>}
            <Button
              variant="ghost"
              size="sm"
              onClick={() => {
                setResult(null);
                setError(null);
                setLoading(true);
              }}
              disabled={loading}
            >
              Refresh
            </Button>
          </div>
        )}
      </div>

      {error && (
        <div className="rounded-md border border-destructive bg-destructive/10 px-3 py-2 text-xs text-destructive">
          {error}
        </div>
      )}

      {!scanId && <div className="text-xs text-muted-foreground">Run a scan to see results here.</div>}

      {result && (
        <div className="grid gap-4 md:grid-cols-2">
          {renderSection("Static Issues", result.static_issues || [])}
          {renderSection("Policy Violations", result.policy_issues || [])}
          {renderSection("AI Architecture Insights", result.ai_architecture_issues?.issues || [])}
          {renderSection("Cost Optimization Suggestions", result.ai_cost_issues?.issues || [])}
        </div>
      )}
    </div>
  );
}

