import { useState } from "react";
import { Spinner } from "./ui/spinner";
import { cn } from "@/lib/utils";

interface AudioFormProps {
  onSubmit: (language: string, audioData: string) => void;
  onClear: () => void;
  isLoading: boolean;
}

const LANGUAGES = [
  { value: "english", label: "English" },
  { value: "hindi", label: "हिन्दी (Hindi)" },
  { value: "telugu", label: "తెలుగు (Telugu)" },
  { value: "tamil", label: "தமிழ் (Tamil)" },
  { value: "malayalam", label: "മലയാളം (Malayalam)" },
];

export function AudioForm({ onSubmit, onClear, isLoading }: AudioFormProps) {
  const [language, setLanguage] = useState("english");
  const [audioBase64, setAudioBase64] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit(language, audioBase64.trim());
  };

  const handleClear = () => {
    setLanguage("english");
    setAudioBase64("");
    onClear();
  };

  return (
    <form onSubmit={handleSubmit}>
      <div className="mb-7 animate-fade-in" style={{ animationDelay: "100ms" }}>
        <label 
          htmlFor="language" 
          className="block text-[13px] font-semibold mb-2.5 text-muted-foreground uppercase tracking-wider"
        >
          🌐 Select Language
        </label>
        <select
          id="language"
          value={language}
          onChange={(e) => setLanguage(e.target.value)}
          className="w-full p-3.5 px-4 input-glass rounded-xl text-foreground text-sm cursor-pointer transition-all duration-300 outline-none focus:ring-0"
        >
          {LANGUAGES.map((lang) => (
            <option key={lang.value} value={lang.value} className="bg-card">
              {lang.label}
            </option>
          ))}
        </select>
      </div>

      <div className="mb-7 animate-fade-in" style={{ animationDelay: "200ms" }}>
        <label 
          htmlFor="audioBase64" 
          className="block text-[13px] font-semibold mb-2.5 text-muted-foreground uppercase tracking-wider"
        >
          🎙️ Paste Base64 Audio
        </label>
        <textarea
          id="audioBase64"
          value={audioBase64}
          onChange={(e) => setAudioBase64(e.target.value)}
          placeholder="Paste Base64-encoded audio string here..."
          className="w-full p-3.5 px-4 input-glass rounded-xl text-foreground text-[13px] font-mono resize-y min-h-[140px] transition-all duration-300 outline-none focus:ring-0 placeholder:text-muted-foreground/50"
        />
      </div>

      <div className="flex gap-3 mb-7 flex-col sm:flex-row">
        <button
          type="submit"
          disabled={isLoading}
          className={cn(
            "flex-1 py-3.5 px-6 rounded-xl text-[15px] font-semibold uppercase tracking-wider transition-all duration-300 relative overflow-hidden",
            "btn-gradient text-primary-foreground",
            isLoading && "opacity-60 cursor-not-allowed"
          )}
        >
          {isLoading ? (
            <span className="flex items-center justify-center">
              <Spinner />
              Processing...
            </span>
          ) : (
            "Process Audio"
          )}
        </button>
        
        <button
          type="button"
          onClick={handleClear}
          disabled={isLoading}
          className="flex-1 py-3.5 px-6 rounded-xl text-[15px] font-semibold uppercase tracking-wider transition-all duration-300 bg-muted/10 text-muted-foreground border border-border hover:bg-muted/20 hover:border-muted-foreground/50"
        >
          Clear
        </button>
      </div>
    </form>
  );
}
