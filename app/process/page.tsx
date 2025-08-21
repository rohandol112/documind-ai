"use client"

import { useState, useEffect } from "react"
import { motion } from "framer-motion"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { ArrowLeft, FileText, Zap, Eye, CheckCircle, Clock } from "lucide-react"
import Link from "next/link"

export default function ProcessPage() {
  const [processingStage, setProcessingStage] = useState(0)
  const [progress, setProgress] = useState(0)

  const stages = [
    { name: "Uploading", description: "Securing your documents", icon: FileText },
    { name: "OCR Processing", description: "Extracting text content", icon: Eye },
    { name: "AI Analysis", description: "Generating embeddings", icon: Zap },
    { name: "RAG Integration", description: "Building knowledge base", icon: CheckCircle },
  ]

  useEffect(() => {
    const timer = setInterval(() => {
      setProgress((prev) => {
        if (prev >= 100) {
          clearInterval(timer)
          return 100
        }
        return prev + 2
      })
    }, 100)

    const stageTimer = setInterval(() => {
      setProcessingStage((prev) => {
        if (prev >= stages.length - 1) {
          clearInterval(stageTimer)
          return prev
        }
        return prev + 1
      })
    }, 2500)

    return () => {
      clearInterval(timer)
      clearInterval(stageTimer)
    }
  }, [])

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
              <Link href="/upload">
                <ArrowLeft className="w-4 h-4 mr-2" />
                Back to Upload
              </Link>
            </Button>
            <div>
              <h1 className="text-3xl font-bold text-white">Processing Documents</h1>
              <p className="text-white/70">AI is analyzing your documents</p>
            </div>
          </div>
        </div>

        <div className="max-w-4xl mx-auto space-y-8">
          {/* Processing Progress */}
          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.6 }}>
            <Card className="glass-solid border-white/20">
              <CardHeader>
                <CardTitle className="text-white">Processing Progress</CardTitle>
                <CardDescription className="text-white/70">
                  Your documents are being processed with advanced AI
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                <div className="space-y-2">
                  <div className="flex justify-between text-sm">
                    <span className="text-white/70">Overall Progress</span>
                    <span className="text-white">{progress}%</span>
                  </div>
                  <Progress value={progress} className="h-2" />
                </div>

                {/* Processing Stages */}
                <div className="space-y-4">
                  {stages.map((stage, index) => {
                    const Icon = stage.icon
                    const isActive = index === processingStage
                    const isCompleted = index < processingStage
                    const isPending = index > processingStage

                    return (
                      <motion.div
                        key={stage.name}
                        initial={{ opacity: 0, x: -20 }}
                        animate={{ opacity: 1, x: 0 }}
                        transition={{ delay: index * 0.1 }}
                        className={`flex items-center space-x-4 p-4 rounded-lg transition-all ${
                          isActive
                            ? "glass-card border-purple-400/50"
                            : isCompleted
                              ? "glass-card border-green-400/30"
                              : "glass-card border-white/10"
                        }`}
                      >
                        <div
                          className={`p-2 rounded-lg ${
                            isActive
                              ? "bg-purple-500/20 text-purple-400"
                              : isCompleted
                                ? "bg-green-500/20 text-green-400"
                                : "bg-white/10 text-white/40"
                          }`}
                        >
                          {isCompleted ? (
                            <CheckCircle className="w-5 h-5" />
                          ) : isActive ? (
                            <Clock className="w-5 h-5 animate-spin" />
                          ) : (
                            <Icon className="w-5 h-5" />
                          )}
                        </div>
                        <div className="flex-1">
                          <h3
                            className={`font-medium ${
                              isActive ? "text-white" : isCompleted ? "text-green-400" : "text-white/60"
                            }`}
                          >
                            {stage.name}
                          </h3>
                          <p
                            className={`text-sm ${
                              isActive ? "text-white/70" : isCompleted ? "text-green-400/70" : "text-white/40"
                            }`}
                          >
                            {stage.description}
                          </p>
                        </div>
                        {isActive && (
                          <div className="flex space-x-1">
                            <div className="w-2 h-2 bg-purple-400 rounded-full animate-bounce"></div>
                            <div className="w-2 h-2 bg-purple-400 rounded-full animate-bounce delay-100"></div>
                            <div className="w-2 h-2 bg-purple-400 rounded-full animate-bounce delay-200"></div>
                          </div>
                        )}
                      </motion.div>
                    )
                  })}
                </div>

                {progress === 100 && (
                  <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="flex space-x-4 pt-4"
                  >
                    <Button asChild className="glass-button-solid flex-1">
                      <Link href="/results">
                        <Eye className="w-4 h-4 mr-2" />
                        View Results
                      </Link>
                    </Button>
                    <Button
                      asChild
                      variant="outline"
                      className="border-white/30 text-white hover:bg-white/10 bg-transparent"
                    >
                      <Link href="/upload">Upload More</Link>
                    </Button>
                  </motion.div>
                )}
              </CardContent>
            </Card>
          </motion.div>

          {/* Processing Details */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.2 }}
          >
            <Card className="glass-solid border-white/20">
              <CardHeader>
                <CardTitle className="text-white">What's Happening</CardTitle>
                <CardDescription className="text-white/70">Behind the scenes AI processing</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid md:grid-cols-2 gap-6">
                  <div>
                    <h3 className="text-white font-medium mb-3">Document Analysis</h3>
                    <ul className="space-y-2 text-white/70 text-sm">
                      <li>• Extracting text using advanced OCR</li>
                      <li>• Identifying document structure</li>
                      <li>• Processing images and tables</li>
                      <li>• Generating searchable content</li>
                    </ul>
                  </div>
                  <div>
                    <h3 className="text-white font-medium mb-3">AI Integration</h3>
                    <ul className="space-y-2 text-white/70 text-sm">
                      <li>• Creating semantic embeddings</li>
                      <li>• Building knowledge vectors</li>
                      <li>• Preparing RAG database</li>
                      <li>• Optimizing for queries</li>
                    </ul>
                  </div>
                </div>
              </CardContent>
            </Card>
          </motion.div>
        </div>
      </div>
    </div>
  )
}
