import { ArrowUpIcon } from "lucide-react";

import { Button } from "@/components/ui/button";

export function CardPost() {
  return (
    <div className="flex flex-wrap items-center gap-2 md:flex-row">
      <Button variant="outline">Button777</Button>
      <Button variant="outline" size="icon" aria-label="Submit">
        <ArrowUpIcon />
      </Button>
    </div>
  );
}
