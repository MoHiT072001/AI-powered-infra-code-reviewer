import * as React from "react";
import { cn } from "@/lib/utils";

const severityStyles: Record<string, string> = {
  low: "bg-emerald-900 text-emerald-200 border-emerald-700",
  medium: "bg-amber-900 text-amber-200 border-amber-700",
  high: "bg-red-900 text-red-200 border-red-700",
  critical: "bg-rose-900 text-rose-100 border-rose-700",
  default: "bg-secondary text-secondary-foreground border-border",
};

export interface BadgeProps extends React.HTMLAttributes<HTMLDivElement> {
  severity?: "low" | "medium" | "high" | "critical";
}

export function Badge({ className, severity, ...props }: BadgeProps) {
  const style = severity ? severityStyles[severity] : severityStyles.default;
  return (
    <div
      className={cn(
        "inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium",
        style,
        className
      )}
      {...props}
    />
  );
}

