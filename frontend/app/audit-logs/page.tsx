import { DashboardShell } from "@/components/layout/dashboard-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, Td, Th } from "@/components/ui/table";

const logs = [
  { action: "service_created", actor: "platform@example.com", target: "invoice-agent", time: "4 min ago" },
  { action: "api_key_rotated", actor: "platform@example.com", target: "Platform SDK", time: "18 min ago" },
  { action: "policy_violation_created", actor: "system", target: "workflow-engine", time: "22 min ago" },
] as const;

export default function AuditLogsPage() {
  return (
    <DashboardShell
      title="Audit Logs"
      description="Review security-relevant actions across services, keys, policies, gateway failures, and incidents."
    >
      <Card>
        <CardHeader>
          <CardTitle>Recent Activity</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <thead>
              <tr>
                <Th>Action</Th>
                <Th>Actor</Th>
                <Th>Target</Th>
                <Th>Time</Th>
              </tr>
            </thead>
            <tbody>
              {logs.map((log) => (
                <tr key={`${log.action}-${log.time}`}>
                  <Td className="font-medium">{log.action}</Td>
                  <Td>{log.actor}</Td>
                  <Td>{log.target}</Td>
                  <Td className="text-muted-foreground">{log.time}</Td>
                </tr>
              ))}
            </tbody>
          </Table>
        </CardContent>
      </Card>
    </DashboardShell>
  );
}
