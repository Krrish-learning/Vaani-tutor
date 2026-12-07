/**
 * Text-to-speech behind an interface so a richer voice can replace this later.
 */

export interface TextToSpeech {
  supported: boolean;
  speak: (text: string, onEnd?: () => void) => void;
  stop: () => void;
}

function pickIndianVoice(): SpeechSynthesisVoice | null {
  if (typeof window === "undefined" || !window.speechSynthesis) return null;
  const voices = window.speechSynthesis.getVoices();
  return (
    voices.find((v) => v.lang?.toLowerCase() === "en-in") ??
    voices.find((v) => v.lang?.toLowerCase().startsWith("en")) ??
    null
  );
}

export function createBrowserTts(): TextToSpeech {
  const supported =
    typeof window !== "undefined" && typeof window.speechSynthesis !== "undefined";

  return {
    supported,
    speak(text, onEnd) {
      if (!supported) {
        onEnd?.();
        return;
      }
      window.speechSynthesis.cancel();
      const utter = new SpeechSynthesisUtterance(text);
      utter.lang = "en-IN";
      const voice = pickIndianVoice();
      if (voice) utter.voice = voice;
      utter.rate = 0.98;
      utter.onend = () => onEnd?.();
      utter.onerror = () => onEnd?.();
      window.speechSynthesis.speak(utter);
    },
    stop() {
      if (supported) window.speechSynthesis.cancel();
    },
  };
}
