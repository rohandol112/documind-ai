"use client"

import { useState } from "react"
import { motion } from "framer-motion"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Badge } from "@/components/ui/badge"
import { ArrowLeft, Download, Eye, FileText, Copy, Share2, Star, Clock, CheckCircle } from "lucide-react"
import Link from "next/link"

export default function ResultsPage() {
  const [selectedDocument, setSelectedDocument] = useState(0)

  const processedDocuments = [
    {
      id: 1,
      name: "Financial Report Q4.pdf",
      type: "PDF",
      size: "2.4 MB",
      processed: true,
      confidence: 98,
      pages: 24,
      extractedText: "Lorem ipsum dolor sit amet, consectetur adipiscing elit...",
      summary:
        "This financial report covers Q4 performance with revenue growth of 15% and operational improvements across all departments.",
      keyInsights: [
        "Revenue increased by 15% compared to Q3",
        "Operating expenses reduced by 8%",
        "Customer acquisition cost improved by 12%",
        "Market expansion into 3 new regions",
      ],
      downloadFormats: ["PDF", "DOCX", "TXT", "JSON"],
    },
    {
      id: 2,
      name: "Contract Agreement.docx",
      type: "DOCX",
      size: "1.2 MB",
      processed: true,
      confidence: 95,
      pages: 8,
      extractedText: "Service Agreement between Company A and Company B...",
      summary:
        "A comprehensive service agreement outlining terms, conditions, and deliverables for a 12-month partnership.",
      keyInsights: [
        "Contract duration: 12 months",
        "Total value: $250,000",
        "Monthly deliverables specified",
        "Termination clause included",
      ],
      downloadFormats: ["PDF", "DOCX", "TXT", "JSON"],
    },
  ]

  const currentDoc = processedDocuments[selectedDocument]

  const handleDownload = (format: string) => {
    // Simulate download
    console.log(`Downloading ${currentDoc.name} as ${format}`)
  }

  const handleCopyText = () => {
    navigator.clipboard.writeText(currentDoc.extractedText)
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
            <Button asChild variant="ghost" className="text-white/70 hover:text-white">
              <Link href="/dashboard">
                <ArrowLeft className="w-4 h-4 mr-2" />
                Back to Dashboard
              </Link>
            </Button>
            <div>
              <h1 className="text-3xl font-bold text-white">Document Results</h1>
              <p className="text-white/70">View and download your processed documents</p>
            </div>
          </div>
          <div className="flex space-x-2">
            <Button variant="outline" className="border-white/30 text-white hover:bg-white/10 bg-transparent">
              <Share2 className="w-4 h-4 mr-2" />
              Share
            </Button>
            <Button className="glass-button-solid">
              <Star className="w-4 h-4 mr-2" />
              Save to Favorites
            </Button>
          </div>
        </div>

        <div className="max-w-7xl mx-auto grid lg:grid-cols-3 gap-8">
          {/* Document List */}
          <div className="lg:col-span-1">
            <Card className="glass-solid border-white/20">
              <CardHeader>
                <CardTitle className="text-white">Processed Documents</CardTitle>
                <CardDescription className="text-white/70">Select a document to view results</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                {processedDocuments.map((doc, index) => (
                  <motion.div
                    key={doc.id}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: index * 0.1 }}
                    onClick={() => setSelectedDocument(index)}
                    className={`p-4 rounded-lg cursor-pointer transition-all ${
                      selectedDocument === index
                        ? "glass-card border-purple-400/50 bg-purple-500/10"
                        : "glass-card border-white/10 hover:border-white/20"
                    }`}
                  >
                    <div className="flex items-start space-x-3">
                      {doc.type === "PDF" ? (
                        <FileText className="w-6 h-6 text-red-400 mt-1" />
                      ) : (
                        <FileText className="w-6 h-6 text-blue-400 mt-1" />
                      )}
                      <div className="flex-1 min-w-0">
                        <h3 className="text-white font-medium truncate">{doc.name}</h3>
                        <p className="text-white/60 text-sm">
                          {doc.size} • {doc.pages} pages
                        </p>
                        <div className="flex items-center space-x-2 mt-2">
                          <Badge variant="secondary" className="bg-green-500/20 text-green-400 border-green-400/30">
                            <CheckCircle className="w-3 h-3 mr-1" />
                            Processed
                          </Badge>
                          <span className="text-white/60 text-xs">{doc.confidence}% confidence</span>
                        </div>
                      </div>
                    </div>
                  </motion.div>
                ))}
              </CardContent>
            </Card>
          </div>

          {/* Document Details */}
          <div className="lg:col-span-2 space-y-6">
            {/* Document Overview */}
            <motion.div initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} transition={{ duration: 0.6 }}>
              <Card className="glass-solid border-white/20">
                <CardHeader>
                  <div className="flex items-center justify-between">
                    <div>
                      <CardTitle className="text-white">{currentDoc.name}</CardTitle>
                      <CardDescription className="text-white/70">
                        Processed with {currentDoc.confidence}% confidence
                      </CardDescription>
                    </div>
                    <div className="flex space-x-2">
                      <Button
                        size="sm"
                        variant="outline"
                        className="border-white/30 text-white hover:bg-white/10 bg-transparent"
                      >
                        <Eye className="w-4 h-4 mr-2" />
                        Preview
                      </Button>
                      <Button size="sm" onClick={handleCopyText} className="glass-button-solid">
                        <Copy className="w-4 h-4 mr-2" />
                        Copy Text
                      </Button>
                    </div>
                  </div>
                </CardHeader>
                <CardContent>
                  <Tabs defaultValue="summary" className="w-full">
                    <TabsList className="glass-solid border-white/20 mb-6">
                      <TabsTrigger value="summary">Summary</TabsTrigger>
                      <TabsTrigger value="insights">Key Insights</TabsTrigger>
                      <TabsTrigger value="text">Extracted Text</TabsTrigger>
                    </TabsList>

                    <TabsContent value="summary" className="space-y-4">
                      <div className="glass-card border-white/10 rounded-lg p-4">
                        <h3 className="text-white font-medium mb-3">AI-Generated Summary</h3>
                        <p className="text-white/80 leading-relaxed">{currentDoc.summary}</p>
                      </div>
                    </TabsContent>

                    <TabsContent value="insights" className="space-y-4">
                      <div className="glass-card border-white/10 rounded-lg p-4">
                        <h3 className="text-white font-medium mb-4">Key Insights</h3>
                        <ul className="space-y-3">
                          {currentDoc.keyInsights.map((insight, index) => (
                            <li key={index} className="flex items-start space-x-3">
                              <div className="w-2 h-2 bg-purple-400 rounded-full mt-2 flex-shrink-0"></div>
                              <span className="text-white/80">{insight}</span>
                            </li>
                          ))}
                        </ul>
                      </div>
                    </TabsContent>

                    <TabsContent value="text" className="space-y-4">
                      <div className="glass-card border-white/10 rounded-lg p-4">
                        <h3 className="text-white font-medium mb-3">Extracted Text</h3>
                        <div className="bg-black/20 rounded-lg p-4 max-h-64 overflow-y-auto">
                          <p className="text-white/70 text-sm font-mono leading-relaxed">{currentDoc.extractedText}</p>
                        </div>
                      </div>
                    </TabsContent>
                  </Tabs>
                </CardContent>
              </Card>
            </motion.div>

            {/* Download Options */}
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.6, delay: 0.2 }}
            >
              <Card className="glass-solid border-white/20">
                <CardHeader>
                  <CardTitle className="text-white">Download Options</CardTitle>
                  <CardDescription className="text-white/70">
                    Export your processed document in various formats
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                    {currentDoc.downloadFormats.map((format) => (
                      <Button
                        key={format}
                        onClick={() => handleDownload(format)}
                        variant="outline"
                        className="border-white/30 text-white hover:bg-white/10 bg-transparent h-auto p-4 flex-col space-y-2"
                      >
                        <Download className="w-6 h-6" />
                        <span className="font-medium">{format}</span>
                        <span className="text-xs text-white/60">
                          {format === "PDF"
                            ? "Original format"
                            : format === "DOCX"
                              ? "Editable document"
                              : format === "TXT"
                                ? "Plain text"
                                : "Structured data"}
                        </span>
                      </Button>
                    ))}
                  </div>

                  <div className="mt-6 p-4 glass-card border-white/10 rounded-lg">
                    <div className="flex items-center space-x-3 mb-3">
                      <Clock className="w-5 h-5 text-purple-400" />
                      <h3 className="text-white font-medium">Processing Details</h3>
                    </div>
                    <div className="grid grid-cols-2 gap-4 text-sm">
                      <div>
                        <span className="text-white/60">Processing Time:</span>
                        <span className="text-white ml-2">2.3 seconds</span>
                      </div>
                      <div>
                        <span className="text-white/60">Confidence Score:</span>
                        <span className="text-white ml-2">{currentDoc.confidence}%</span>
                      </div>
                      <div>
                        <span className="text-white/60">Pages Processed:</span>
                        <span className="text-white ml-2">{currentDoc.pages}</span>
                      </div>
                      <div>
                        <span className="text-white/60">File Size:</span>
                        <span className="text-white ml-2">{currentDoc.size}</span>
                      </div>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </motion.div>
          </div>
        </div>
      </div>
    </div>
  )
}
