import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";

export interface InsightCardProps {
  title: string;
  value: string;
  delta?: number;
  description?: string;
  className?: string;
}

export function InsightCard({
  title,
  value,
  delta,
  description,
  className,
}: InsightCardProps) {
  return (
    <Card className={cn(className)}>
      <CardHeader className="pb-2">
        <CardTitle className="text-sm font-medium text-muted-foreground">
          {title}
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="text-2xl font-mono font-bold">{value}</div>
        {delta !== undefined && (
          <Badge
            variant={delta > 0 ? "default" : "secondary"}
            className="mt-1"
          >
            {delta > 0 ? "+" : ""}
            {delta}% vs last month
          </Badge>
        )}
        {description && (
          <p className="text-xs text-muted-foreground mt-2">{description}</p>
        )}
      </CardContent>
    </Card>
  );
}
