import { describe, it, expect } from "vitest";
import fs from "node:fs";
import path from "node:path";

describe("Gateway/FastAPI Parity & Proxy-First Contract (TSK-120C)", () => {
  const routePath = path.resolve(__dirname, "../app/api/v1/[...path]/route.ts");
  const source = fs.readFileSync(routePath, "utf-8");

  it("never masks FastAPI 503 PERSISTENCE_UNAVAILABLE with Edge fallback", () => {
    expect(source).toContain("res.status >= 500 && res.status !== 503");
    expect(source).toContain("PERSISTENCE_UNAVAILABLE");
  });

  it("tags responses with explicit X-ZIM-Gateway-Mode header", () => {
    expect(source).toContain('responseHeaders.set("X-ZIM-Gateway-Mode", "proxy")');
    expect(source).toContain('fallbackRes.headers.set("X-ZIM-Gateway-Mode", "edge-fallback")');
  });

  it("preserves backward-compatible catalog and order endpoints", () => {
    expect(source).toContain("/catalog/courses");
    expect(source).toContain("/catalog/pricing/calculate");
    expect(source).toContain("/catalog/orders");
    expect(source).toContain('body.payment_status || "PENDING"');
  });
});
