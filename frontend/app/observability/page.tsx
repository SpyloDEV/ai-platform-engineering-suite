import { LiveLogViewer } from "@/components/dashboard/live-log-viewer";
import { DashboardShell } from "@/components/layout/dashboard-shell";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, Td, Th } from "@/components/ui/table";

const events = [
  { service: "invoice-agent", level: "info", message: "gateway invoke completed", time: "2 min ago" },
  { service: "document-processor", level: "warning", message: "latency above threshold", time: "8 min ago" },
  { service: "workflow-engine", level: "error", message: "service marked offline", time: "18 min ago" },
] as const;

export default function ObservabilityPage() {
  return (
    <DashboardShell
      title="Observability"
      description="Inspect service health events, execution logs, gateway failures, realtime streams, and operational signals."
    >
      <div className="grid gap-4 xl:grid-cols-[1.1fr_0.9fr]">
        <Card>
          <CardHeader>
            <CardTitle>Platform Logs</CardTitle>
          </CardHeader>
          <CardContent>
            <Table>
              <thead>
                <tr>
                  <Th>Service</Th>
                  <Th>Level</Th>
                  <Th>Message</Th>
                  <Th>Time</Th>
                </tr>
              </thead>
              <tbody>
                {events.map((event) => (
                  <tr key={`${event.service}-${event.message}`}>
                    <Td className="font-medium">{event.service}</Td>
                    <Td>
                      <Badge tone={event.level === "error" ? "failed" : event.level === "warning" ? "paused" : "completed"}>
                        {event.level}
                      </Badge>
                    </Td>
                    <Td>{event.message}</Td>
                    <Td className="text-muted-foreground">{event.time}</Td>
                  </tr>
                ))}
              </tbody>
            </Table>
          </CardContent>
        </Card>
        <LiveLogViewer />
      </div>
    </DashboardShell>
  );
}
