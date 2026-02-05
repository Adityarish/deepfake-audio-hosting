interface ConfidenceBarProps {
  score: number;
}

function getConfidenceColor(score: number): string {
  if (score >= 0.8) return "hsl(160, 84%, 39%)"; // Green - High confidence
  if (score >= 0.6) return "hsl(38, 92%, 50%)";  // Amber - Medium confidence
  return "hsl(0, 84%, 60%)";                      // Red - Low confidence
}

export function ConfidenceBar({ score }: ConfidenceBarProps) {
  const percentage = score * 100;
  const color = getConfidenceColor(score);

  return (
    <div className="w-full h-2 bg-muted/20 rounded overflow-hidden mt-2">
      <div
        className="h-full rounded transition-all duration-600 ease-out"
        style={{
          width: `${percentage}%`,
          backgroundColor: color,
          boxShadow: `0 0 10px ${color}`,
        }}
      />
    </div>
  );
}
