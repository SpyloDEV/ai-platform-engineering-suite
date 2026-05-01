import { useQuery } from "@tanstack/react-query";

export function useDashboardData() {
  return useQuery({
    queryKey: ["dashboard"],
    queryFn: async () => ({
      kpis: [
        { label: "Services", value: 38, delta: "+6" },
        { label: "Gateway requests", value: "1.8M", delta: "+14%" },
        { label: "Monthly cost", value: "$4.2K", delta: "-8%" },
        { label: "Policy pass rate", value: "96.7%", delta: "+2.1%" },
      ],
      activity: [
        "invoice-agent passed production policy evaluation",
        "Gateway route support-agent invoked 18,442 times today",
        "API key Platform SDK rotated by platform owner",
        "document-processor emitted degraded health event",
      ],
    }),
  });
}
