import { UploadPanels } from "@/components/UploadPanels";
import { ScanResults } from "@/components/ScanResults";
import { Badge } from "@/components/ui/badge";

export default function HomePage() {
  const searchParams =
    typeof window === "undefined"
      ? null
      : new URLSearchParams(window.location.search ?? "");
  const initialScanId = searchParams?.get("scan") ?? null;

  return (
    <div className="space-y-10">
      <header className="space-y-3">
        <div className="inline-flex items-center gap-2 rounded-full border border-border bg-secondary/60 px-3 py-1 text-xs text-muted-foreground">
          <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
          Terraform AI Infrastructure Analyzer
        </div>
        <div className="flex flex-col gap-3 md:flex-row md:items-end md:justify-between">
          <div>
            <h1 className="text-2xl font-semibold tracking-tight md:text-3xl">
              AI-Powered Terraform Infrastructure Code Reviewer
            </h1>
            <p className="mt-1 max-w-2xl text-sm text-muted-foreground">
              Upload or paste Terraform to run static analysis, OPA policy evaluation, dependency graph analysis, and
              Groq-powered reasoning for security, resilience, and cost efficiency.
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <Badge>Static Validation</Badge>
            <Badge>OPA Policies</Badge>
            <Badge>Graph Analysis</Badge>
            <Badge>Groq AI</Badge>
          </div>
        </div>
      </header>

      <UploadPanels
        onScanQueued={(scanId) => {
          if (typeof window !== "undefined") {
            const url = new URL(window.location.href);
            url.searchParams.set("scan", scanId);
            window.history.replaceState({}, "", url.toString());
          }
        }}
      />

      <ScanResults scanId={initialScanId} />
    </div>
  );
}

