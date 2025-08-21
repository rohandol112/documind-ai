"use client"

import type React from "react"

import { useState, useCallback } from "react"
import { motion, AnimatePresence } from "framer-motion"
import { Upload, File, X, CheckCircle, AlertCircle, Loader2 } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Progress } from "@/components/ui/progress"
import { useSession } from "next-auth/react"
import { documentAPI } from "@/lib/api"
import { toast } from "sonner"

// Extend the session type to include user id
declare module "next-auth" {
  interface Session {
    user: {
      id: string
      name?: string | null
      email?: string | null
      image?: string | null
    }
  }
}

interface UploadedFile {
  id: string
  name: string
  size: number
  type: string
  status: "uploading" | "completed" | "error"
  progress: number
  file?: File
  documentId?: string
  errorMessage?: string
}

const formatFileSize = (bytes: number): string => {
  if (bytes === 0) return "0 Bytes"
  const k = 1024
  const sizes = ["Bytes", "KB", "MB", "GB"]
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + " " + sizes[i]
}

export function UploadZone() {
  const { data: session } = useSession()
  const [files, setFiles] = useState<UploadedFile[]>([])
  const [isDragOver, setIsDragOver] = useState(false)

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(true)
  }, [])

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(false)
  }, [])

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(false)

    const droppedFiles = Array.from(e.dataTransfer.files)
    processFiles(droppedFiles)
  }, [])

  const handleFileSelect = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      const selectedFiles = Array.from(e.target.files)
      processFiles(selectedFiles)
    }
  }, [])

  const processFiles = (fileList: File[]) => {
    if (!session?.user?.id) {
      toast.error("Please log in to upload files")
      return
    }

    const newFiles: UploadedFile[] = fileList.map((file) => ({
      id: Math.random().toString(36).substr(2, 9),
      name: file.name,
      size: file.size,
      type: file.type,
      status: "uploading",
      progress: 0,
      file,
    }))

    setFiles((prev) => [...prev, ...newFiles])

    // Upload files to FastAPI backend
    newFiles.forEach((fileData) => {
      uploadToBackend(fileData)
    })
  }

  const uploadToBackend = async (fileData: UploadedFile) => {
    if (!session?.user?.id || !fileData.file) return

    try {
      // Update progress to show upload starting
      setFiles((prev) =>
        prev.map((file) =>
          file.id === fileData.id ? { ...file, progress: 10 } : file
        )
      )

      // Upload to FastAPI backend
      const response = await documentAPI.upload(
        fileData.file,
        session.user.id,
        true // Extract flashcards
      ) as {
        success: boolean
        data?: {
          status: string
          document_id: string
          flashcards_generated?: number
        }
        message?: string
      }

      // Simulate progress updates during processing
      const progressInterval = setInterval(() => {
        setFiles((prev) =>
          prev.map((file) => {
            if (file.id === fileData.id && file.progress < 90) {
              return { ...file, progress: Math.min(file.progress + 10, 90) }
            }
            return file
          })
        )
      }, 500)

      // Wait a bit for processing simulation
      setTimeout(() => {
        clearInterval(progressInterval)
        
        if (response.success && response.data?.status === "success") {
          setFiles((prev) =>
            prev.map((file) =>
              file.id === fileData.id
                ? {
                    ...file,
                    progress: 100,
                    status: "completed",
                    documentId: response.data?.document_id,
                  }
                : file
            )
          )
          
          toast.success(`Successfully processed ${fileData.name}`, {
            description: response.data?.flashcards_generated 
              ? `Generated ${response.data.flashcards_generated} flashcards`
              : "Document analyzed and indexed"
          })
        } else {
          throw new Error(response.message || "Upload failed")
        }
      }, 2000)

    } catch (error) {
      console.error("Upload error:", error)
      
      setFiles((prev) =>
        prev.map((file) =>
          file.id === fileData.id
            ? {
                ...file,
                status: "error",
                errorMessage: error instanceof Error ? error.message : "Upload failed",
              }
            : file
        )
      )
      
      toast.error(`Failed to upload ${fileData.name}`, {
        description: error instanceof Error ? error.message : "Unknown error occurred"
      })
    }
  }

  const removeFile = (fileId: string) => {
    setFiles((prev) => prev.filter((file) => file.id !== fileId))
  }

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return "0 Bytes"
    const k = 1024
    const sizes = ["Bytes", "KB", "MB", "GB"]
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return Number.parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + " " + sizes[i]
  }

  return (
    <div className="w-full">
      {/* Upload Drop Zone */}
      <motion.div
        className={`
          relative border-2 border-dashed rounded-2xl p-12 text-center transition-all duration-500
          bg-card/50 border-primary/40 backdrop-blur-sm
          ${isDragOver ? "border-accent bg-primary/10 scale-105" : ""}
        `}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        whileHover={{
          scale: 1.02,
          rotateX: 2,
          rotateY: 2,
        }}
        whileTap={{ scale: 0.98 }}
        style={{
          transformStyle: "preserve-3d",
          perspective: "1000px",
        }}
      >
        <input
          type="file"
          multiple
          accept=".pdf,.doc,.docx,.txt,.png,.jpg,.jpeg"
          onChange={handleFileSelect}
          className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
        />

        <motion.div
          animate={{
            y: isDragOver ? -10 : 0,
            scale: isDragOver ? 1.1 : 1,
          }}
          transition={{ type: "spring", stiffness: 300, damping: 20 }}
        >
          <Upload className="w-16 h-16 mx-auto mb-6 text-primary" />
        </motion.div>

        <h3 className="text-2xl font-semibold mb-4 text-foreground">Drop your documents here</h3>
        <p className="text-foreground/70 mb-6 max-w-md mx-auto">
          Support for PDF, DOC, DOCX, TXT, PNG, JPG files up to 10MB each
        </p>

        <Button
          size="lg"
          className="bg-primary text-primary-foreground hover:bg-primary/90 border-primary/50 font-semibold shadow-lg"
        >
          Choose Files
        </Button>
      </motion.div>

      {/* Uploaded Files List */}
      <AnimatePresence>
        {files.length > 0 && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            exit={{ opacity: 0, height: 0 }}
            className="mt-8 space-y-4"
          >
            <h4 className="text-lg font-semibold text-foreground mb-4">Uploaded Files ({files.length})</h4>

            {files.map((file, index) => (
              <motion.div
                key={file.id}
                initial={{ opacity: 0, x: -20, rotateX: -10 }}
                animate={{ opacity: 1, x: 0, rotateX: 0 }}
                exit={{ opacity: 0, x: 20, rotateX: 10 }}
                transition={{ delay: index * 0.1 }}
                className="bg-card/70 border border-primary/30 rounded-xl p-4 flex items-center gap-4 backdrop-blur-sm"
                whileHover={{
                  scale: 1.02,
                  rotateX: 1,
                  rotateY: 1,
                }}
                style={{
                  transformStyle: "preserve-3d",
                }}
              >
                <div className="flex-shrink-0">
                  <File className="w-8 h-8 text-primary" />
                </div>

                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between mb-2">
                    <p className="text-sm font-medium text-foreground truncate">{file.name}</p>
                    <div className="flex items-center gap-2">
                      {file.status === "completed" && <CheckCircle className="w-5 h-5 text-green-500" />}
                      {file.status === "error" && <AlertCircle className="w-5 h-5 text-destructive" />}
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => removeFile(file.id)}
                        className="text-foreground/60 hover:text-foreground"
                      >
                        <X className="w-4 h-4" />
                      </Button>
                    </div>
                  </div>

                  <div className="flex items-center gap-4">
                    <Progress value={file.progress} className="flex-1 h-2" />
                    <span className="text-xs text-foreground/60">{formatFileSize(file.size)}</span>
                  </div>
                </div>
              </motion.div>
            ))}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
