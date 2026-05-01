import { RadioTower } from "lucide-react";
import { DashboardShell } from "@/components/layout/dashboard-shell";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, Td, Th } from "@/components/ui/table";

const logs = [
  { service: "invoice-agent", status: "200", latency: "84 ms", tokens: 442, cost: "$0.0011" },
  { service: "support-agent", status: "200", latency: "121 ms", tokens: 311, cost: "$0.0008" },
  { service: "workflow-engine", status: "503", latency: "19 ms", tokens: 0, cost: "$0.0000" },
] as const;

export default function GatewayPage() {
  return (
    <DashboardShell
      title="API Gateway"
      description="Simulated gateway access for registered AI services with API key auth, rate limits, usage logs, and mock upstream responses."
      action={
        <Button>
          <RadioTower className="h-4 w-4" />
          Create Route
        </Button>
      }
    >
      <Card>
        <CardHeader>
          <CardTitle>Gateway Request Logs</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <thead>
              <tr>
                <Th>Service</Th>
                <Th>Status</Th>
                <Th>Latency</Th>
                <Th>Tokens</Th>
                <Th>Cost</Th>
              </tr>
            </thead>
            <tbody>
              {logs.map((log) => (
                <tr key={`${log.service}-${log.status}`}>
                  <Td className="font-medium">{log.service}</Td>
                  <Td>
                    <Badge tone={log.status === "200" ? "completed" : "failed"}>{log.status}</Badge>
                  </Td>
                  <Td>{log.latency}</Td>
                  <Td>{log.tokens}</Td>
                  <Td>{log.cost}</Td>
                </tr>
              ))}
            </tbody>
          </Table>
        </CardContent>
      </Card>
    </DashboardShell>
  );
}
