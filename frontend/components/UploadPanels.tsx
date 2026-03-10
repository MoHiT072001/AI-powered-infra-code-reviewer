"use client";

import { useState } from "react";
import { Button } from "./ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "./ui/card";
import { uploadTerraform, triggerScan } from "@/lib/api";

interface Props {
  onScanQueued: (scanId: string) => void;
}

export function UploadPanels({ onScanQueued }: Props) {
  const [files, setFiles] = useState<File[]>([]);
  const [code, setCode] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleRunScan() {
    setError(null);
    setLoading(true);
    try {
      let scanId: string | undefined;

      if (files.length > 0) {
        const upload = await uploadTerraform(files);
        scanId = upload.scan_id;
      }

      const res = await triggerScan({
        terraform_code: code || undefined,
        scan_id: scanId,
      });

      onScanQueued(res.scan_id);
    } catch (e: any) {
      setError(e?.message ?? "Failed to start scan");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="grid gap-6 md:grid-cols-2">
      <Card>
        <CardHeader>
          <CardTitle>Upload Terraform .tf Files</CardTitle>
        </CardHeader>
        <CardContent>
          <input
            type="file"
            multiple
            accept=".tf"
            onChange={(e) => setFiles(Array.from(e.target.files || []))}
            className="block w-full text-sm text-muted-foreground file:mr-4 file:rounded-md file:border-0 file:bg-primary file:px-3 file:py-1.5 file:text-sm file:font-semibold file:text-primary-foreground hover:file:bg-primary/90"
          />
          <p className="mt-2 text-xs text-muted-foreground">
            Files are processed in an isolated temporary directory. Maximum 5 MB per file.
          </p>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Paste Terraform Code</CardTitle>
        </CardHeader>
        <CardContent>
          <textarea
            value={code}
            onChange={(e) => setCode(e.target.value)}
            className="mt-1 h-48 w-full rounded-md border border-border bg-secondary/40 p-2 text-sm font-mono outline-none focus:ring-2 focus:ring-ring"
            placeholder='resource "aws_instance" "web" { ... }'
          />
        </CardContent>
      </Card>

      <div className="md:col-span-2 flex items-center justify-between">
        <div className="text-xs text-muted-foreground">
          Terraform AI Infrastructure Analyzer combines static scanners, OPA policies, graph analysis, and Groq AI to
          surface deep infrastructure risks.
        </div>
        <Button onClick={handleRunScan} disabled={loading}>
          {loading ? "Running scan..." : "Run Full Scan"}
        </Button>
      </div>

      {error && (
        <div className="md:col-span-2 rounded-md border border-destructive bg-destructive/10 px-3 py-2 text-xs text-destructive">
          {error}
        </div>
      )}
    </div>
  );
}

