import { ExecutionChart } from "@/components/charts/execution-chart";
import { KpiCard } from "@/components/dashboard/kpi-card";
import { DashboardShell } from "@/components/layout/dashboard-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export default function UsagePage() {
  return (
    <DashboardShell
      title="Usage and Cost"
      description="Track request volume, token consumption, latency, errors, quotas, and mock AI platform cost."
    >
      <div className="space-y-4">
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          <KpiCard label="Requests" value="1.8M" delta="+14%" />
          <KpiCard label="Tokens" value="842M" delta="+11%" />
          <KpiCard label="Cost" value="$4.2K" delta="-8%" />
          <KpiCard label="Avg latency" value="118 ms" delta="-22 ms" />
        </div>
        <Card>
          <CardHeader>
            <CardTitle>Daily Gateway Usage</CardTitle>
          </CardHeader>
          <CardContent>
            <ExecutionChart />
          </CardContent>
        </Card>
      </div>
    </DashboardShell>
  );
}
