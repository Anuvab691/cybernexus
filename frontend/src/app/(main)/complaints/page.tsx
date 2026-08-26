import Link from "next/link"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"

async function getComplaints() {
  // Add a cache buster or 'no-store' if we want live data always
  const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/api/complaints`, { cache: 'no-store' });
  if (!res.ok) {
    // Return empty array if backend is down or errors
    return [];
  }
  return res.json();
}

export default async function ComplaintsList() {
  const complaints = await getComplaints();

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold">Complaints</h1>
        <Link href="/complaints/new">
          <Button>Submit Complaint</Button>
        </Link>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Recent Complaints</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Case Number</TableHead>
                <TableHead>Title</TableHead>
                <TableHead>Category</TableHead>
                <TableHead>Date</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>Risk Score</TableHead>
                <TableHead></TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {complaints.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={7} className="text-center text-muted-foreground py-8">
                    No complaints found. (Make sure backend is running!)
                  </TableCell>
                </TableRow>
              ) : null}
              {complaints.map((c: any) => (
                <TableRow key={c.id}>
                  <TableCell className="font-medium">{c.case_number || c.id}</TableCell>
                  <TableCell>{c.title}</TableCell>
                  <TableCell>{c.category}</TableCell>
                  <TableCell>{c.date}</TableCell>
                  <TableCell>
                    <Badge variant={c.status === 'NEW' ? 'warning' : c.status === 'RESOLVED' ? 'success' : 'default'}>
                      {c.status}
                    </Badge>
                  </TableCell>
                  <TableCell>
                    <span className={`font-bold ${c.riskScore > 80 ? 'text-destructive' : c.riskScore > 50 ? 'text-yellow-500' : 'text-green-500'}`}>
                      {c.riskScore}/100
                    </span>
                  </TableCell>
                  <TableCell className="text-right">
                    <Link href={`/complaints/${c.id}`}>
                      <Button variant="outline" size="sm">View Details</Button>
                    </Link>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </div>
  )
}
