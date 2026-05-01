import { DashboardOverview } from "@/components/dashboard/dashboard-overview";
import { DashboardShell } from "@/components/layout/dashboard-shell";
import { Button } from "@/components/ui/button";

export default function DashboardPage() {
  return (
    <DashboardShell
      title="Platform Overview"
      description="Monitor AI services, gateway usage, policy health, incidents, cost, and developer self-service from one internal platform."
      action={<Button>Register Service</Button>}
    >
      <DashboardOverview />
    </DashboardShell>
  );
}
