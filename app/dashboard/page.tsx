"use client"

import { useState, useEffect } from "react"
import { motion } from "framer-motion"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Upload, FileText, ImageIcon, Download, Eye, Search, Plus } from "lucide-react"
import Link from "next/link"
import { useSession } from "next-auth/react"
import { useRouter } from "next/navigation"
import { Navbar } from "@/components/navbar"
import { Footer } from "@/components/footer"

export default function DashboardPage() {
  const { data: session, status } = useSession()
  const router = useRouter()
  const [recentDocuments] = useState([
    { id: 1, name: "Financial Report Q4.pdf", type: "PDF", size: "2.4 MB", processed: true },
    { id: 2, name: "Contract Agreement.docx", type: "DOCX", size: "1.2 MB", processed: true },
    { id: 3, name: "Invoice_2024.jpg", type: "Image", size: "856 KB", processed: false },
  ])

  useEffect(() => {
    if (status === "loading") return // Still loading
    if (!session) {
      router.push("/auth/login")
    }
  }, [session, status, router])

  if (status === "loading") {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 flex items-center justify-center">
        <div className="text-white text-xl">Loading...</div>
      </div>
    )
  }

  if (!session) {
    return null
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
      <Navbar isAuthenticated={true} />

      {/* Background Effects */}
      <div className="absolute inset-0 overflow-hidden">
        <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-purple-500/10 rounded-full blur-3xl animate-pulse" />
        <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-blue-500/10 rounded-full blur-3xl animate-pulse delay-1000" />
      </div>

      <div className="relative z-10 p-6 pt-24">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-bold text-white">Dashboard</h1>
            <p className="text-white/70">Welcome back, {session.user?.name || session.user?.email}!</p>
          </div>
          <Button asChild className="glass-button-solid">
            <Link href="/upload">
              <Plus className="w-4 h-4 mr-2" />
              Upload Document
            </Link>
          </Button>
        </div>

        {/* Quick Actions */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}>
            <Card className="glass-solid border-white/20 hover:border-purple-400/50 transition-all cursor-pointer">
              <CardContent className="p-6 text-center">
                <Upload className="w-12 h-12 text-purple-400 mx-auto mb-4" />
                <h3 className="text-lg font-semibold text-white mb-2">Upload Documents</h3>
                <p className="text-white/70 text-sm">Upload PDFs, images, and documents for AI processing</p>
              </CardContent>
            </Card>
          </motion.div>

          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }}>
            <Card className="glass-solid border-white/20 hover:border-purple-400/50 transition-all cursor-pointer">
              <CardContent className="p-6 text-center">
                <Search className="w-12 h-12 text-purple-400 mx-auto mb-4" />
                <h3 className="text-lg font-semibold text-white mb-2">Query Documents</h3>
                <p className="text-white/70 text-sm">Ask questions and get AI-powered insights</p>
              </CardContent>
            </Card>
          </motion.div>

          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.3 }}>
            <Card className="glass-solid border-white/20 hover:border-purple-400/50 transition-all cursor-pointer">
              <CardContent className="p-6 text-center">
                <Download className="w-12 h-12 text-purple-400 mx-auto mb-4" />
                <h3 className="text-lg font-semibold text-white mb-2">Download Results</h3>
                <p className="text-white/70 text-sm">Export processed documents and analysis</p>
              </CardContent>
            </Card>
          </motion.div>
        </div>

        {/* Recent Documents */}
        <Card className="glass-solid border-white/20">
          <CardHeader>
            <CardTitle className="text-white">Recent Documents</CardTitle>
            <CardDescription className="text-white/70">Your recently uploaded and processed documents</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {recentDocuments.map((doc, index) => (
                <motion.div
                  key={doc.id}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: index * 0.1 }}
                  className="flex items-center justify-between p-4 glass-card border-white/10 rounded-lg"
                >
                  <div className="flex items-center space-x-4">
                    {doc.type === "PDF" ? (
                      <FileText className="w-8 h-8 text-red-400" />
                    ) : doc.type === "Image" ? (
                      <ImageIcon className="w-8 h-8 text-green-400" />
                    ) : (
                      <FileText className="w-8 h-8 text-blue-400" />
                    )}
                    <div>
                      <h4 className="text-white font-medium">{doc.name}</h4>
                      <p className="text-white/60 text-sm">
                        {doc.size} • {doc.type}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center space-x-2">
                    <span
                      className={`px-2 py-1 rounded-full text-xs ${
                        doc.processed ? "bg-green-500/20 text-green-400" : "bg-yellow-500/20 text-yellow-400"
                      }`}
                    >
                      {doc.processed ? "Processed" : "Processing"}
                    </span>
                    <Button size="sm" variant="ghost" className="text-white/70 hover:text-white">
                      <Eye className="w-4 h-4" />
                    </Button>
                    <Button size="sm" variant="ghost" className="text-white/70 hover:text-white">
                      <Download className="w-4 h-4" />
                    </Button>
                  </div>
                </motion.div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>

      <Footer />
    </div>
  )
}
