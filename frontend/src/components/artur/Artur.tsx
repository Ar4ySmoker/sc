import { Button } from "@/components/ui/button"
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { AspectRatio } from "@radix-ui/react-aspect-ratio"
import { Badge } from "@/components/ui/badge"

export default function Artur() {
  return (
   <Card className="w-full max-w-sm">
     <AspectRatio ratio={16 / 9} className="w-full max-w-sm rounded-lg bg-muted">
      
    </AspectRatio>
    <Badge className="m-5 rounded-xl">bagde</Badge>
    <CardHeader className="w-full flex  justify-between">

      <div>
      <CardTitle>Post Name</CardTitle>
      <CardDescription>
          Имя автора поста
        </CardDescription>
      </div>

      <div>
        29.06.2024
      </div>

    </CardHeader>
    
   </Card>
  
  );
}
