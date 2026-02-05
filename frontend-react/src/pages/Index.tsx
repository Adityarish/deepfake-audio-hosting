import { useState, useEffect } from "react";
import { AudioForm } from "@/components/AudioForm";
import { AlertMessage } from "@/components/AlertMessage";
import { ResultSection } from "@/components/ResultSection";

const API_URL = "http://13.200.222.206:8000/api/voice-detection";
const API_KEY = "hehtrfh32435rekdf32e4rwfdsjkl324rwqesdjkl3reqwd324";

interface Alert {
  message: string;
  type: "error" | "success";
}

interface ApiResponse {
  status: string;
  language?: string;
  classification?: string;
  confidenceScore: number;
  explanation?: string;
  error?: string;
  detail?: string;
}

function isValidBase64(str: string): boolean {
  if (!str || typeof str !== "string") return false;
  try {
    return btoa(atob(str)) === str;
  } catch {
    return false;
  }
}

export default function Index() {
  const [isLoading, setIsLoading] = useState(false);
  const [alert, setAlert] = useState<Alert | null>(null);
  const [result, setResult] = useState<ApiResponse | null>(null);

  useEffect(() => {
    // Health check on load
    const checkHealth = async () => {
      try {
        const response = await fetch(API_URL.replace("/api/voice-detection", "/health"), {
          method: "GET",
          headers: {
            "X-API-Key": API_KEY,
            "Content-Type": "application/json",
          },
        });
        
        if (response.ok) {
          console.log("✓ API is running and accessible");
        } else {
          console.warn("⚠ API returned status:", response.status);
        }
      } catch {
        console.warn("⚠ Cannot connect to API at", API_URL);
        console.warn("Make sure the server is running");
      }
    };

    checkHealth();
  }, []);

  const handleSubmit = async (language: string, audioData: string) => {
    setAlert(null);
    setResult(null);

    if (!audioData) {
      setAlert({ message: "Please paste Base64 audio data", type: "error" });
      return;
    }

    if (!isValidBase64(audioData)) {
      setAlert({ message: "Invalid Base64 format. Please check your input.", type: "error" });
      return;
    }

    setIsLoading(true);

    try {
      const response = await fetch(API_URL, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-API-Key": API_KEY,
        },
        body: JSON.stringify({
          audioBase64: audioData,
          language: language,
        }),
        mode: "cors",
        credentials: "omit",
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      const data: ApiResponse = await response.json();

      if (data.status !== "success") {
        const errorMessage = data.error || data.detail || "Failed to process audio";
        setAlert({ message: errorMessage, type: "error" });
        return;
      }

      setResult(data);
      setAlert({ message: "Audio processed successfully!", type: "success" });
    } catch (error) {
      console.error("Error:", error);
      let errorMsg = "Network error occurred.";

      if (error instanceof Error) {
        if (error.message.includes("Failed to fetch")) {
          errorMsg = `Cannot connect to API. Make sure the server is running at ${API_URL}`;
        } else {
          errorMsg = error.message;
        }
      }

      setAlert({ message: errorMsg, type: "error" });
    } finally {
      setIsLoading(false);
    }
  };

  const handleClear = () => {
    setAlert(null);
    setResult(null);
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-5">
      <div className="w-full max-w-[600px]">
        {/* Header */}
        <header className="text-center mb-10 animate-slide-down">
          <h1 className="text-4xl md:text-[42px] font-extrabold gradient-text mb-2.5 tracking-tight">
            🎵 Deepfake Detector
          </h1>
          <p className="text-base text-muted-foreground font-light">
            AI-powered voice authenticity verification
          </p>
        </header>

        {/* Card */}
        <div className="glass-card rounded-[20px] p-6 sm:p-10 animate-slide-up">
          <AudioForm
            onSubmit={handleSubmit}
            onClear={handleClear}
            isLoading={isLoading}
          />

          {alert && <AlertMessage message={alert.message} type={alert.type} />}
          
          <ResultSection data={result!} visible={!!result} />
        </div>
      </div>
    </div>
  );
}
