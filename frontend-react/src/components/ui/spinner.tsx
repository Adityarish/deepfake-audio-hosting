import { cn } from "@/lib/utils";

interface SpinnerProps {
  className?: string;
}

export function Spinner({ className }: SpinnerProps) {
  return (
    <span
      className={cn(
        "inline-block w-3 h-3 border-2 border-primary/30 border-t-primary rounded-full animate-spin-slow mr-2",
        className
      )}
    />
  );
}
