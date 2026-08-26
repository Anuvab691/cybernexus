"use client"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Badge } from "@/components/ui/badge"

const indicators = [
  { value: '+1-555-0199', type: 'PHONE', sightings: 12, firstSeen: '2024-03-01', lastSeen: '2024-03-24' },
  { value: 'http://secure-update-bank.com', type: 'URL', sightings: 8, firstSeen: '2024-03-20', lastSeen: '2024-03-24' },
  { value: '192.168.1.100', type: 'IP', sightings: 45, firstSeen: '2024-01-15', lastSeen: '2024-03-23' },
  { value: 'john.doe@scammer.com', type: 'EMAIL', sightings: 3, firstSeen: '2024-03-22', lastSeen: '2024-03-22' },
]

export default function IntelligencePage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Threat Intelligence</h1>
        <p className="text-muted-foreground">Database of all extracted indicators of compromise (IOCs).</p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Top Suspicious Indicators</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Indicator</TableHead>
                <TableHead>Type</TableHead>
                <TableHead>Sightings</TableHead>
                <TableHead>First Seen</TableHead>
                <TableHead>Last Seen</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {indicators.map((ind, i) => (
                <TableRow key={i}>
                  <TableCell className="font-medium">{ind.value}</TableCell>
                  <TableCell><Badge variant="outline">{ind.type}</Badge></TableCell>
                  <TableCell>{ind.sightings}</TableCell>
                  <TableCell>{ind.firstSeen}</TableCell>
                  <TableCell>{ind.lastSeen}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </div>
  )
}
