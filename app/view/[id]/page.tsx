"use client"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"
import { ArrowLeft, Download, ZoomIn, ZoomOut, RotateCw, Maximize2 } from "lucide-react"
import Link from "next/link"

export default function ViewDocumentPage({ params }: { params: { id: string } }) {
  const [zoom, setZoom] = useState(100)
  const [rotation, setRotation] = useState(0)

  const handleZoomIn = () => setZoom((prev) => Math.min(prev + 25, 200))
  const handleZoomOut = () => setZoom((prev) => Math.max(prev - 25, 50))
  const handleRotate = () => setRotation((prev) => (prev + 90) % 360)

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
              <Link href="/results">
                <ArrowLeft className="w-4 h-4 mr-2" />
                Back to Results
              </Link>
            </Button>
            <div>
              <h1 className="text-3xl font-bold text-white">Document Viewer</h1>
              <p className="text-white/70">Financial Report Q4.pdf</p>
            </div>
          </div>

          {/* Viewer Controls */}
          <div className="flex items-center space-x-2">
            <Button
              size="sm"
              onClick={handleZoomOut}
              variant="outline"
              className="border-white/30 text-white bg-transparent"
            >
              <ZoomOut className="w-4 h-4" />
            </Button>
            <span className="text-white text-sm px-3">{zoom}%</span>
            <Button
              size="sm"
              onClick={handleZoomIn}
              variant="outline"
              className="border-white/30 text-white bg-transparent"
            >
              <ZoomIn className="w-4 h-4" />
            </Button>
            <Button
              size="sm"
              onClick={handleRotate}
              variant="outline"
              className="border-white/30 text-white bg-transparent"
            >
              <RotateCw className="w-4 h-4" />
            </Button>
            <Button size="sm" variant="outline" className="border-white/30 text-white bg-transparent">
              <Maximize2 className="w-4 h-4" />
            </Button>
            <Button size="sm" className="glass-button-solid">
              <Download className="w-4 h-4 mr-2" />
              Download
            </Button>
          </div>
        </div>

        {/* Document Viewer */}
        <div className="max-w-6xl mx-auto">
          <Card className="glass-solid border-white/20">
            <CardContent className="p-6">
              <div className="bg-white rounded-lg shadow-2xl overflow-hidden">
                <div
                  className="transition-all duration-300 origin-center"
                  style={{
                    transform: `scale(${zoom / 100}) rotate(${rotation}deg)`,
                    minHeight: "800px",
                  }}
                >
                  {/* Simulated Document Content */}
                  <div className="p-8 text-gray-900">
                    <div className="text-center mb-8">
                      <h1 className="text-3xl font-bold mb-2">FINANCIAL REPORT</h1>
                      <h2 className="text-xl text-gray-600">Q4 2024</h2>
                    </div>

                    <div className="space-y-6">
                      <section>
                        <h3 className="text-lg font-semibold mb-3 text-purple-800">Executive Summary</h3>
                        <p className="text-gray-700 leading-relaxed">
                          This quarter has shown remarkable growth across all key performance indicators. Revenue has
                          increased by 15% compared to the previous quarter, while operational efficiency has improved
                          significantly through strategic initiatives and process optimization.
                        </p>
                      </section>

                      <section>
                        <h3 className="text-lg font-semibold mb-3 text-purple-800">Key Metrics</h3>
                        <div className="grid grid-cols-2 gap-4">
                          <div className="bg-gray-50 p-4 rounded">
                            <div className="text-2xl font-bold text-green-600">$2.4M</div>
                            <div className="text-sm text-gray-600">Total Revenue</div>
                          </div>
                          <div className="bg-gray-50 p-4 rounded">
                            <div className="text-2xl font-bold text-blue-600">15%</div>
                            <div className="text-sm text-gray-600">Growth Rate</div>
                          </div>
                        </div>
                      </section>

                      <section>
                        <h3 className="text-lg font-semibold mb-3 text-purple-800">Market Analysis</h3>
                        <p className="text-gray-700 leading-relaxed">
                          Market conditions have been favorable, with increased demand in our core sectors. The
                          expansion into three new regional markets has contributed significantly to our growth
                          trajectory.
                        </p>
                      </section>
                    </div>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}
