import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { AlertTriangle, Network, Search } from "lucide-react"
import Link from "next/link"

async function getComplaint(id: string) {
  const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/complaints/${id}`, { cache: 'no-store' })
  if (!res.ok) return null
  return res.json()
}

async function getSimilar(id: string) {
  const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/complaints/${id}/similar`, { cache: 'no-store' })
  if (!res.ok) return []
  return res.json()
}

export default async function ComplaintDetail({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params
  const data = await getComplaint(id)
  const similar = await getSimilar(id)

  if (!data) {
    return <div className="p-8 text-center text-xl">Complaint not found. Make sure the backend is running.</div>
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-start">
        <div>
          <div className="flex items-center gap-3 mb-2">
            <h1 className="text-3xl font-bold">{data.case_number || data.id}</h1>
            <Badge variant="warning">{data.status}</Badge>
            <Badge variant="outline">{data.date}</Badge>
          </div>
          <h2 className="text-xl text-muted-foreground">{data.title}</h2>
        </div>
        <div className="flex gap-2">
          <Link href={`/investigations/${id}`}>
            <Button><Network className="mr-2 h-4 w-4"/> Open Investigation Graph</Button>
          </Link>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="md:col-span-2 space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>AI Analysis & Classification</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex flex-wrap gap-4">
                <div className="space-y-1">
                  <p className="text-sm font-medium text-muted-foreground">Category</p>
                  <Badge variant="default">{data.category}</Badge>
                </div>
                <div className="space-y-1">
                  <p className="text-sm font-medium text-muted-foreground">Confidence</p>
                  <p className="font-semibold">{data.confidence.toFixed(1)}%</p>
                </div>
              </div>
              <div className="space-y-2 mt-4">
                <p className="text-sm font-medium text-muted-foreground">Original Description</p>
                <div className="p-4 bg-secondary/50 rounded-md text-sm leading-relaxed">
                  {data.description}
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Extracted Entities (Indicators)</CardTitle>
              <CardDescription>Automatically identified indicators of compromise.</CardDescription>
            </CardHeader>
            <CardContent>
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Type</TableHead>
                    <TableHead>Value</TableHead>
                    <TableHead>Status</TableHead>
                    <TableHead></TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {data.entities.map((e: any, i: number) => (
                    <TableRow key={i}>
                      <TableCell className="font-medium">{e.type}</TableCell>
                      <TableCell>{e.value}</TableCell>
                      <TableCell>
                        {e.isSuspicious ? (
                          <Badge variant="destructive">Suspicious</Badge>
                        ) : (
                          <Badge variant="outline">Neutral</Badge>
                        )}
                      </TableCell>
                      <TableCell className="text-right">
                        <Button variant="ghost" size="sm"><Search className="h-4 w-4"/></Button>
                      </TableCell>
                    </TableRow>
                  ))}
                  {data.entities.length === 0 && (
                    <TableRow>
                      <TableCell colSpan={4} className="text-center text-muted-foreground">No indicators found.</TableCell>
                    </TableRow>
                  )}
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        </div>

        <div className="space-y-6">
          <Card className="border-destructive/50 border-2">
            <CardHeader className="pb-2">
              <CardTitle className="flex items-center text-destructive">
                <AlertTriangle className="mr-2 h-5 w-5" /> Risk Assessment
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-4xl font-bold text-destructive mb-2">{data.riskScore}/100</div>
              <p className="text-sm text-muted-foreground whitespace-pre-wrap leading-relaxed">{data.riskExplanation}</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Similar Complaints</CardTitle>
              <CardDescription>Vector similarity & exact match results</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {similar.length === 0 ? (
                  <p className="text-sm text-muted-foreground">No similar complaints found.</p>
                ) : null}
                {similar.map((s: any, i: number) => (
                  <div key={i} className="flex flex-col space-y-2 p-3 bg-secondary/30 rounded-md border border-secondary">
                    <div className="flex items-center justify-between">
                      <Link href={`/complaints/${s.complaint_id}`} className="text-sm font-bold hover:underline text-primary">
                        {s.case_number}
                      </Link>
                      <Badge variant="outline" className="text-xs">
                        {(s.similarity_score * 100).toFixed(0)}% Match
                      </Badge>
                    </div>
                    <p className="text-sm font-medium truncate">{s.title}</p>
                    <p className="text-xs text-muted-foreground leading-tight">{s.explanation}</p>
                    {s.shared_indicators && s.shared_indicators.length > 0 && (
                      <div className="flex flex-wrap gap-1 mt-1">
                        {s.shared_indicators.map((ind: string, idx: number) => (
                          <span key={idx} className="text-[10px] bg-primary/20 text-primary px-1.5 py-0.5 rounded-sm">
                            {ind}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}
