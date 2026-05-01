import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

const logs = [
  "[10:42:01] gateway invoke service=invoice-agent status=200 latency=84ms",
  "[10:42:02] policy warning service=document-processor code=version_required",
  "[10:42:02] rate limit window api_key=sk_live_X9d2 usage=42/120",
  "[10:42:03] incident update service=workflow-engine status=investigating",
];

export function LiveLogViewer() {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Realtime Platform Events</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="rounded-md border bg-slate-950 p-4 font-mono text-xs text-cyan-100">
          {logs.map((line) => (
            <p key={line} className="py-1">
              {line}
            </p>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
