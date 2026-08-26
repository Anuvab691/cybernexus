"use client"
import { Shield } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { useRouter } from "next/navigation"

export default function LoginPage() {
  const router = useRouter()
  return (
    <div className="flex h-screen items-center justify-center bg-background">
      <Card className="w-[400px]">
        <CardHeader className="text-center">
          <div className="flex justify-center mb-4">
            <Shield className="h-12 w-12 text-primary" />
          </div>
          <CardTitle className="text-2xl">Sign in to CyberNexus</CardTitle>
          <p className="text-sm text-muted-foreground mt-2">Enter your credentials to access the SOC</p>
        </CardHeader>
        <CardContent>
          <form className="space-y-4" onSubmit={(e) => { e.preventDefault(); router.push('/dashboard') }}>
            <div className="space-y-2">
              <label className="text-sm font-medium">Email / Investigator ID</label>
              <Input type="email" placeholder="investigator@cybernexus.gov" required />
            </div>
            <div className="space-y-2">
              <label className="text-sm font-medium">Password</label>
              <Input type="password" required />
            </div>
            <Button type="submit" className="w-full">Authenticate</Button>
          </form>
        </CardContent>
      </Card>
    </div>
  )
}
