/**
 * Speech-to-text behind a small interface so Whisper/Deepgram can replace this later.
 */

export type SttHandlers = {
  onPartial: (text: string) => void;
  onFinal: (text: string) => void;
  onError: (message: string) => void;
  onEnd: () => void;
};

export interface SpeechToText {
  supported: boolean;
  start: (handlers: SttHandlers) => Promise<void>;
  stop: () => void;
}

type SpeechRecognitionLike = {
  continuous: boolean;
  interimResults: boolean;
  lang: string;
  maxAlternatives?: number;
  onresult: ((event: SpeechRecognitionEventLike) => void) | null;
  onerror: ((event: { error: string }) => void) | null;
  onend: (() => void) | null;
  start: () => void;
  stop: () => void;
  abort: () => void;
};

type SpeechRecognitionEventLike = {
  resultIndex: number;
  results: ArrayLike<{
    isFinal: boolean;
    0: { transcript: string };
  }>;
};

function getRecognitionConstructor():
  | (new () => SpeechRecognitionLike)
  | null {
  if (typeof window === "undefined") return null;
  const w = window as Window & {
    SpeechRecognition?: new () => SpeechRecognitionLike;
    webkitSpeechRecognition?: new () => SpeechRecognitionLike;
  };
  return w.SpeechRecognition ?? w.webkitSpeechRecognition ?? null;
}

function mapSttError(code: string): string | null {
  switch (code) {
    case "aborted":
    case "no-speech":
      return null;
    case "not-allowed":
    case "service-not-allowed":
      return "Microphone permission is blocked. Allow mic access for this site in the browser address bar, then try again — or type your answer.";
    case "audio-capture":
      return "No microphone was found. Plug one in, or type your answer.";
    case "network":
      return "Speech recognition needs a network connection (Chrome uses an online service). Check your internet, or type your answer.";
    case "bad-grammar":
    case "language-not-supported":
      return "This language setting is not supported for speech here. Type your answer instead.";
    default:
      return "Could not listen just now. Allow the mic if asked, then try again — or type your answer.";
  }
}

async function ensureMicPermission(): Promise<string | null> {
  if (typeof window === "undefined") {
    return "Speech recognition is only available in the browser.";
  }
  if (!window.isSecureContext) {
    return "Microphone needs a secure page. Open http://localhost:3000 (not a LAN IP) and try again, or type your answer.";
  }
  if (!navigator.mediaDevices?.getUserMedia) {
    return "This browser cannot access the microphone. Type your answer instead.";
  }

  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    // Release hardware immediately — Web Speech API opens its own capture.
    stream.getTracks().forEach((track) => track.stop());
    return null;
  } catch (err) {
    const name = err instanceof DOMException ? err.name : "";
    if (name === "NotAllowedError" || name === "PermissionDeniedError") {
      return "Microphone permission is blocked. Allow mic access for this site, then try again — or type your answer.";
    }
    if (name === "NotFoundError" || name === "DevicesNotFoundError") {
      return "No microphone was found. Plug one in, or type your answer.";
    }
    return "Could not open the microphone. Check system privacy settings, then try again — or type your answer.";
  }
}

export function createBrowserStt(): SpeechToText {
  const Ctor = getRecognitionConstructor();
  let recognition: SpeechRecognitionLike | null = null;
  let stopping = false;

  return {
    supported: Boolean(Ctor),
    async start(handlers) {
      if (!Ctor) {
        handlers.onError(
          "This browser does not support speech recognition. Type your answer instead.",
        );
        return;
      }

      // Always reset previous session to avoid InvalidStateError.
      if (recognition) {
        try {
          recognition.onresult = null;
          recognition.onerror = null;
          recognition.onend = null;
          recognition.abort();
        } catch {
          /* ignore */
        }
        recognition = null;
      }

      const permissionError = await ensureMicPermission();
      if (permissionError) {
        handlers.onError(permissionError);
        handlers.onEnd();
        return;
      }

      stopping = false;
      const instance = new Ctor();
      recognition = instance;
      // continuous helps users finish a full answer before we stop on tap.
      instance.continuous = true;
      instance.interimResults = true;
      instance.lang = "en-IN";
      instance.maxAlternatives = 1;

      instance.onresult = (event) => {
        let interim = "";
        let finalText = "";
        for (let i = event.resultIndex; i < event.results.length; i += 1) {
          const result = event.results[i];
          const piece = result[0]?.transcript ?? "";
          if (result.isFinal) finalText += `${piece} `;
          else interim += piece;
        }
        if (interim) handlers.onPartial(interim.trim());
        if (finalText.trim()) handlers.onFinal(finalText.trim());
      };

      instance.onerror = (event) => {
        const message = mapSttError(event.error);
        if (message) handlers.onError(message);
        // onend usually follows; avoid double state flips when we aborted on purpose.
        if (stopping) return;
      };

      instance.onend = () => {
        if (recognition === instance) recognition = null;
        handlers.onEnd();
      };

      try {
        instance.start();
      } catch {
        handlers.onError(
          "Could not start listening. Wait a second and tap the mic again, or type your answer.",
        );
        handlers.onEnd();
      }
    },
    stop() {
      stopping = true;
      if (!recognition) return;
      try {
        recognition.stop();
      } catch {
        try {
          recognition.abort();
        } catch {
          /* ignore */
        }
      }
    },
  };
}
