import { describe, expect, it } from "vitest";

function clamp(value: number): number {
  return Math.max(0, Math.min(100, Math.round(value)));
}

describe("score clamp", () => {
  it("clamps to 0-100", () => {
    expect(clamp(-5)).toBe(0);
    expect(clamp(140)).toBe(100);
    expect(clamp(66.6)).toBe(67);
  });
});
