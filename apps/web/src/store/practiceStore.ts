"use client";

import { create } from "zustand";
import type { ChatMessage, PracticeState, ScenarioId } from "@/lib/types";

type PracticeStore = {
  scenario: ScenarioId;
  customContext: string;
  sessionId: string | null;
  messages: ChatMessage[];
  draft: string;
  partialTranscript: string;
  state: PracticeState;
  errorMessage: string | null;
  voiceReplies: boolean;
  activeDrillPrompt: string | null;
  setScenario: (scenario: ScenarioId) => void;
  setCustomContext: (value: string) => void;
  setSessionId: (id: string | null) => void;
  setMessages: (messages: ChatMessage[]) => void;
  addMessage: (message: ChatMessage) => void;
  updateLastUserFeedback: (messageId: string, feedback: ChatMessage["feedback"]) => void;
  setDraft: (value: string) => void;
  setPartialTranscript: (value: string) => void;
  setState: (state: PracticeState) => void;
  setError: (message: string | null) => void;
  setVoiceReplies: (value: boolean) => void;
  setActiveDrillPrompt: (value: string | null) => void;
  resetSessionLocal: () => void;
};

export const usePracticeStore = create<PracticeStore>((set) => ({
  scenario: "interview",
  customContext: "",
  sessionId: null,
  messages: [],
  draft: "",
  partialTranscript: "",
  state: "idle",
  errorMessage: null,
  voiceReplies: true,
  activeDrillPrompt: null,
  setScenario: (scenario) => set({ scenario }),
  setCustomContext: (customContext) => set({ customContext }),
  setSessionId: (sessionId) => set({ sessionId }),
  setMessages: (messages) => set({ messages }),
  addMessage: (message) => set((s) => ({ messages: [...s.messages, message] })),
  updateLastUserFeedback: (messageId, feedback) =>
    set((s) => ({
      messages: s.messages.map((m) => (m.id === messageId ? { ...m, feedback } : m)),
    })),
  setDraft: (draft) => set({ draft }),
  setPartialTranscript: (partialTranscript) => set({ partialTranscript }),
  setState: (state) => set({ state }),
  setError: (errorMessage) => set({ errorMessage, state: errorMessage ? "error" : "idle" }),
  setVoiceReplies: (voiceReplies) => set({ voiceReplies }),
  setActiveDrillPrompt: (activeDrillPrompt) => set({ activeDrillPrompt }),
  resetSessionLocal: () =>
    set({
      sessionId: null,
      messages: [],
      draft: "",
      partialTranscript: "",
      state: "idle",
      errorMessage: null,
    }),
}));
