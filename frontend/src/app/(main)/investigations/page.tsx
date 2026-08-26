"use client"
import Link from "next/link"
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Button } from "@/components/ui/button"

export default function InvestigationsPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Investigations</h1>
        <p className="text-muted-foreground">Active graph investigations.</p>
      </div>
      <Card>
        <CardHeader>
          <CardTitle>C-2024-001 (Phishing)</CardTitle>
          <CardDescription>Multiple correlated incidents linked by phone and URL.</CardDescription>
        </CardHeader>
        <CardContent>
          <Link href="/investigations/C-2024-001">
            <Button>Open Graph Workspace</Button>
          </Link>
        </CardContent>
      </Card>
    </div>
  )
}
