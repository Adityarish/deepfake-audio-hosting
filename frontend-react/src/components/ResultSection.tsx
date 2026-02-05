import { CheckCircle } from "lucide-react";
import { ConfidenceBar } from "./ConfidenceBar";
import { cn } from "@/lib/utils";

interface ApiResponse {
  status: string;
  language?: string;
  classification?: string;
  confidenceScore: number;
  explanation?: string;
}

interface ResultSectionProps {
  data: ApiResponse;
  visible: boolean;
}

interface ResultItemProps {
  label: string;
  children: React.ReactNode;
  fullWidth?: boolean;
  delay?: number;
}

function ResultItem({ label, children, fullWidth, delay = 0 }: ResultItemProps) {
  return (
    <div
      className={cn(
        "result-item p-5 rounded-xl transition-all duration-300 animate-fade-in",
        fullWidth && "col-span-full"
      )}
      style={{ animationDelay: `${delay}ms` }}
    >
      <label className="block text-xs font-semibold text-muted-foreground mb-2 uppercase tracking-wider">
        {label}
      </label>
      <div className="text-[15px] text-foreground font-medium break-words">
        {children}
      </div>
    </div>
  );
}

export function ResultSection({ data, visible }: ResultSectionProps) {
  if (!visible) return null;

  const confidenceScore = data.confidenceScore * 100;

  return (
    <div className="mt-8 animate-slide-in">
      <div className="flex items-center gap-3 text-base font-bold mb-6 pb-4 border-b-2 border-border uppercase tracking-wider text-success">
        <CheckCircle className="w-5 h-5" />
        Analysis Complete
      </div>
      
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
        <ResultItem label="Language Detected" delay={0}>
          {data.language || "Unknown"}
        </ResultItem>

        <ResultItem label="Classification" delay={50}>
          {data.classification || "Unknown"}
        </ResultItem>

        <ResultItem label="Confidence Score" delay={100}>
          <span>{confidenceScore.toFixed(1)}%</span>
          <ConfidenceBar score={data.confidenceScore} />
        </ResultItem>

        <ResultItem label="Status" delay={150}>
          <span className={data.status === "success" ? "text-success" : "text-destructive"}>
            {data.status || "Unknown"}
          </span>
        </ResultItem>

        <ResultItem label="Analysis Details" fullWidth delay={200}>
          {data.explanation || "No details available"}
        </ResultItem>
      </div>
    </div>
  );
}
