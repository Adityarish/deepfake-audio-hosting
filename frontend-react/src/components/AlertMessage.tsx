import { cn } from "@/lib/utils";
import { CheckCircle, XCircle } from "lucide-react";

interface AlertMessageProps {
  message: string;
  type: "error" | "success";
}

export function AlertMessage({ message, type }: AlertMessageProps) {
  return (
    <div
      className={cn(
        "p-4 rounded-xl mb-5 animate-slide-in flex items-center gap-3",
        type === "error" 
          ? "bg-destructive/10 border-l-4 border-destructive text-destructive" 
          : "bg-success/10 border-l-4 border-success text-success"
      )}
    >
      {type === "error" ? (
        <XCircle className="w-5 h-5 flex-shrink-0" />
      ) : (
        <CheckCircle className="w-5 h-5 flex-shrink-0" />
      )}
      <span>{message}</span>
    </div>
  );
}
