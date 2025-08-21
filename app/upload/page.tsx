"use client"

import { useState, useEffect } from "react"
import { motion } from "framer-motion"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { FileText, ImageIcon, ArrowLeft, Upload, Zap } from "lucide-react"
import Link from "next/link"
import { useSession } from "next-auth/react"
import { useRouter } from "next/navigation"
import { UploadZone } from "@/components/upload-zone"
import { QueryInterface } from "@/components/query-interface"

export default function UploadPage() {
  const { data: session, status } = useSession()
  const router = useRouter()
  const [activeTab, setActiveTab] = useState("documents")
  const [uploadedFiles, setUploadedFiles] = useState<any[]>([])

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
      {/* Background Effects */}
      <div className="absolute inset-0 overflow-hidden">
        <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-purple-500/10 rounded-full blur-3xl animate-pulse" />
        <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-blue-500/10 rounded-full blur-3xl animate-pulse delay-1000" />
      </div>

      <div className="relative z-10 p-6">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div className="flex items-center space-x-4">
            <Button asChild variant="ghost" className="text-white/80 hover:text-white font-medium">
              <Link href="/dashboard">
                <ArrowLeft className="w-4 h-4 mr-2" />
                Back to Dashboard
              </Link>
            </Button>
            <div>
              <h1 className="text-3xl font-bold text-white drop-shadow-lg">Upload & Process</h1>
              <p className="text-white/80 font-medium">Upload your documents and photos for AI analysis</p>
            </div>
          </div>
        </div>

        {/* Upload Tabs */}
        <div className="max-w-6xl mx-auto">
          <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
            <TabsList className="glass-solid border-white/20 mb-8">
              <TabsTrigger value="documents" className="flex items-center space-x-2">
                <FileText className="w-4 h-4" />
                <span>Documents</span>
              </TabsTrigger>
              <TabsTrigger value="photos" className="flex items-center space-x-2">
                <ImageIcon className="w-4 h-4" />
                <span>Photos</span>
              </TabsTrigger>
            </TabsList>

            <TabsContent value="documents" className="space-y-8">
              <div className="grid lg:grid-cols-2 gap-8">
                {/* Document Upload */}
                <motion.div
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ duration: 0.6 }}
                >
                  <Card className="glass-solid border-white/20">
                    <CardHeader>
                      <CardTitle className="text-white flex items-center font-semibold">
                        <Upload className="w-5 h-5 mr-2 text-purple-400" />
                        Upload Documents
                      </CardTitle>
                      <CardDescription className="text-white/80 font-medium">
                        Upload PDFs, Word documents, and text files for processing
                      </CardDescription>
                    </CardHeader>
                    <CardContent>
                      <UploadZone />
                    </CardContent>
                  </Card>
                </motion.div>

                {/* Document Query Interface */}
                <motion.div
                  initial={{ opacity: 0, x: 20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ duration: 0.6, delay: 0.2 }}
                >
                  <Card className="glass-solid border-white/20">
                    <CardHeader>
                      <CardTitle className="text-white flex items-center font-semibold">
                        <Zap className="w-5 h-5 mr-2 text-purple-400" />
                        Ask Questions
                      </CardTitle>
                      <CardDescription className="text-white/80 font-medium">
                        Query your uploaded documents with AI-powered analysis
                      </CardDescription>
                    </CardHeader>
                    <CardContent>
                      <QueryInterface />
                    </CardContent>
                  </Card>
                </motion.div>
              </div>

              {/* Document Processing Features */}
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.6, delay: 0.4 }}
              >
                <Card className="glass-solid border-white/20">
                  <CardHeader>
                    <CardTitle className="text-white font-semibold">Document Processing Features</CardTitle>
                    <CardDescription className="text-white/80 font-medium">
                      Advanced AI capabilities for document analysis
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="grid md:grid-cols-3 gap-6">
                      <div className="text-center">
                        <div className="glass-card border-white/10 rounded-lg p-4 mb-3">
                          <FileText className="w-8 h-8 text-purple-400 mx-auto" />
                        </div>
                        <h3 className="text-white font-semibold mb-2">Text Extraction</h3>
                        <p className="text-white/75 text-sm font-medium">
                          Extract and analyze text from any document format
                        </p>
                      </div>
                      <div className="text-center">
                        <div className="glass-card border-white/10 rounded-lg p-4 mb-3">
                          <Zap className="w-8 h-8 text-purple-400 mx-auto" />
                        </div>
                        <h3 className="text-white font-semibold mb-2">Smart Summaries</h3>
                        <p className="text-white/75 text-sm font-medium">
                          Generate intelligent summaries and key insights
                        </p>
                      </div>
                      <div className="text-center">
                        <div className="glass-card border-white/10 rounded-lg p-4 mb-3">
                          <Upload className="w-8 h-8 text-purple-400 mx-auto" />
                        </div>
                        <h3 className="text-white font-semibold mb-2">Batch Processing</h3>
                        <p className="text-white/75 text-sm font-medium">Process multiple documents simultaneously</p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>
            </TabsContent>

            <TabsContent value="photos" className="space-y-8">
              <div className="grid lg:grid-cols-2 gap-8">
                {/* Photo Upload */}
                <motion.div
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ duration: 0.6 }}
                >
                  <Card className="glass-solid border-white/20">
                    <CardHeader>
                      <CardTitle className="text-white flex items-center font-semibold">
                        <ImageIcon className="w-5 h-5 mr-2 text-purple-400" />
                        Upload Photos
                      </CardTitle>
                      <CardDescription className="text-white/80 font-medium">
                        Upload images, screenshots, and scanned documents
                      </CardDescription>
                    </CardHeader>
                    <CardContent>
                      <UploadZone />
                    </CardContent>
                  </Card>
                </motion.div>

                {/* Photo Query Interface */}
                <motion.div
                  initial={{ opacity: 0, x: 20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ duration: 0.6, delay: 0.2 }}
                >
                  <Card className="glass-solid border-white/20">
                    <CardHeader>
                      <CardTitle className="text-white flex items-center font-semibold">
                        <Zap className="w-5 h-5 mr-2 text-purple-400" />
                        Analyze Images
                      </CardTitle>
                      <CardDescription className="text-white/80 font-medium">
                        Extract text and analyze content from your images
                      </CardDescription>
                    </CardHeader>
                    <CardContent>
                      <QueryInterface />
                    </CardContent>
                  </Card>
                </motion.div>
              </div>

              {/* Photo Processing Features */}
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.6, delay: 0.4 }}
              >
                <Card className="glass-solid border-white/20">
                  <CardHeader>
                    <CardTitle className="text-white font-semibold">Image Processing Features</CardTitle>
                    <CardDescription className="text-white/80 font-medium">
                      Advanced OCR and image analysis capabilities
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="grid md:grid-cols-3 gap-6">
                      <div className="text-center">
                        <div className="glass-card border-white/10 rounded-lg p-4 mb-3">
                          <ImageIcon className="w-8 h-8 text-purple-400 mx-auto" />
                        </div>
                        <h3 className="text-white font-semibold mb-2">OCR Technology</h3>
                        <p className="text-white/75 text-sm font-medium">Extract text from images with high accuracy</p>
                      </div>
                      <div className="text-center">
                        <div className="glass-card border-white/10 rounded-lg p-4 mb-3">
                          <Zap className="w-8 h-8 text-purple-400 mx-auto" />
                        </div>
                        <h3 className="text-white font-semibold mb-2">Content Analysis</h3>
                        <p className="text-white/75 text-sm font-medium">Understand and analyze image content</p>
                      </div>
                      <div className="text-center">
                        <div className="glass-card border-white/10 rounded-lg p-4 mb-3">
                          <Upload className="w-8 h-8 text-purple-400 mx-auto" />
                        </div>
                        <h3 className="text-white font-semibold mb-2">Multi-format Support</h3>
                        <p className="text-white/75 text-sm font-medium">Support for all major image formats</p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>
            </TabsContent>
          </Tabs>
        </div>
      </div>
    </div>
  )
}
