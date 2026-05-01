import { Activity, RadioTower, ShieldCheck } from "lucide-react";
import { DashboardShell } from "@/components/layout/dashboard-shell";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

const services = [
  {
    name: "invoice-agent",
    type: "agent",
    env: "production",
    status: "healthy",
    version: "v1.4.0",
    owner: "Platform AI",
  },
  {
    name: "document-processor",
    type: "document_processor",
    env: "staging",
    status: "degraded",
    version: "v2.1.2",
    owner: "Data Automation",
  },
  {
    name: "workflow-engine",
    type: "workflow",
    env: "production",
    status: "offline",
    version: "v0.9.8",
    owner: "Automation Core",
  },
] as const;

export default function ServicesPage() {
  return (
    <DashboardShell
      title="Service Catalog"
      description="Register, govern, and monitor internal AI services across development, staging, and production."
      action={
        <Button>
          <Activity className="h-4 w-4" />
          New Service
        </Button>
      }
    >
      <div className="grid gap-4 lg:grid-cols-3">
        {services.map((service) => (
          <Card key={service.name}>
            <CardHeader>
              <div className="flex items-start justify-between gap-3">
                <div className="flex items-center gap-3">
                  <div className="rounded-md bg-primary/15 p-2 text-primary">
                    <RadioTower className="h-5 w-5" />
                  </div>
                  <div>
                    <CardTitle>{service.name}</CardTitle>
                    <p className="text-sm text-muted-foreground">{service.type}</p>
                  </div>
                </div>
                <Badge tone={service.status}>{service.status}</Badge>
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-2 gap-3 text-sm">
                <div>
                  <p className="text-muted-foreground">Environment</p>
                  <p className="font-medium">{service.env}</p>
                </div>
                <div>
                  <p className="text-muted-foreground">Version</p>
                  <p className="font-medium">{service.version}</p>
                </div>
              </div>
              <div className="flex items-center gap-2 rounded-md border bg-background p-3 text-sm">
                <ShieldCheck className="h-4 w-4 text-emerald-300" />
                {service.owner}
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </DashboardShell>
  );
}
