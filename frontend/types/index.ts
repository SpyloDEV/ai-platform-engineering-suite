export type Status = "active" | "inactive" | "processing" | "completed" | "failed";

export type AIService = {
  id: string;
  name: string;
  description: string;
  ownerTeam: string;
  serviceType: "agent" | "workflow" | "document_processor" | "chatbot" | "api";
  environment: "development" | "staging" | "production";
  status: "healthy" | "degraded" | "offline";
  version: string;
};

export type GatewayLog = {
  id: string;
  serviceId: string;
  statusCode: number;
  latencyMs: number;
  tokensUsed: number;
  costUsd: number;
  createdAt: string;
};

export type Incident = {
  id: string;
  title: string;
  severity: "low" | "medium" | "high" | "critical";
  status: "open" | "investigating" | "resolved";
  serviceId?: string;
};
