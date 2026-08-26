"use client"
import { useState, useEffect } from "react"
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Radar, RefreshCw, AlertTriangle } from "lucide-react"
import Link from "next/link"

export default function CampaignsPage() {
  const [campaigns, setCampaigns] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const [detecting, setDetecting] = useState(false)

  const fetchCampaigns = async () => {
    setLoading(true)
    try {
      const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/campaigns`, { cache: 'no-store' })
      const data = await res.json()
      setCampaigns(data)
    } catch (e) {
      console.error(e)
    }
    setLoading(false)
  }

  useEffect(() => {
    fetchCampaigns()
  }, [])

  const handleDetect = async () => {
    setDetecting(true)
    try {
      await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/campaigns/detect`, { method: "POST" })
      await fetchCampaigns()
    } catch (e) {
      console.error(e)
    }
    setDetecting(false)
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold">Detected Campaigns</h1>
          <p className="text-muted-foreground">AI-correlated incident clusters representing larger cybercriminal operations.</p>
        </div>
        <Button onClick={handleDetect} disabled={detecting}>
          {detecting ? <RefreshCw className="mr-2 h-4 w-4 animate-spin" /> : <Radar className="mr-2 h-4 w-4" />}
          Run AI Detection
        </Button>
      </div>

      {loading ? (
        <p>Loading campaigns...</p>
      ) : campaigns.length === 0 ? (
        <Card className="flex flex-col items-center justify-center p-12 text-center text-muted-foreground">
          <Radar className="h-12 w-12 mb-4 text-muted" />
          <p className="text-lg font-medium">No campaigns detected</p>
          <p>Click "Run AI Detection" to cluster existing complaints.</p>
        </Card>
      ) : (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {campaigns.map(c => (
            <Card key={c.id} className="flex flex-col">
              <CardHeader className="pb-2">
                <div className="flex justify-between items-start mb-2">
                  <Badge variant={c.status === 'ACTIVE' ? 'destructive' : c.status === 'CLOSED' ? 'secondary' : 'warning'}>{c.status}</Badge>
                  <span className="text-xs font-semibold text-destructive flex items-center">
                    <AlertTriangle className="h-3 w-3 mr-1" /> Risk: {c.riskScore}
                  </span>
                </div>
                <CardTitle className="text-xl leading-tight">{c.name}</CardTitle>
                <CardDescription className="flex justify-between items-center mt-1">
                  <span>{c.primaryTechnique}</span>
                </CardDescription>
              </CardHeader>
              <CardContent className="flex-grow flex flex-col justify-between">
                <div>
                  <p className="text-sm text-muted-foreground mb-4 leading-relaxed">{c.explanation}</p>
                  <p className="text-xs text-muted-foreground italic text-yellow-500/80 mb-4">*Suspected campaign requiring investigation.*</p>
                  
                  <div className="grid grid-cols-2 gap-2 mb-4 bg-muted/30 p-3 rounded-md text-sm">
                    <div>
                      <span className="text-muted-foreground block text-xs">Complaints</span>
                      <span className="font-semibold">{c.complaintCount}</span>
                    </div>
                    <div>
                      <span className="text-muted-foreground block text-xs">Total Loss</span>
                      <span className="font-semibold text-destructive">
                        {c.totalLoss > 0 ? `₹${c.totalLoss.toLocaleString()}` : "Unknown"}
                      </span>
                    </div>
                    <div>
                      <span className="text-muted-foreground block text-xs">Common Phones</span>
                      <span className="font-semibold">{c.commonIndicators.phones}</span>
                    </div>
                    <div>
                      <span className="text-muted-foreground block text-xs">Common URLs</span>
                      <span className="font-semibold">{c.commonIndicators.urls}</span>
                    </div>
                  </div>
                </div>
                
                <Link href={`/investigations/${c.id}`}>
                  <Button variant="outline" className="w-full mt-auto">Investigate Network</Button>
                </Link>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
