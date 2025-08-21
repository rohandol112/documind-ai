"use client"

import type React from "react"

import { useState, useRef, useEffect } from "react"
import { motion, AnimatePresence } from "framer-motion"
import { Send, Bot, User, Sparkles, FileText, Clock } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { ScrollArea } from "@/components/ui/scroll-area"
import { useSession } from "next-auth/react"
import { queryAPI } from "@/lib/api"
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

interface QueryMessage {
  id: string
  type: "user" | "assistant"
  content: string
  timestamp: Date
  sources?: string[]
}

export function QueryInterface() {
  const { data: session } = useSession()
  const [messages, setMessages] = useState<QueryMessage[]>([
    {
      id: "welcome",
      type: "assistant",
      content:
        "Hello! I'm your AI document assistant. Upload some documents and ask me anything about them. I can help you extract insights, summarize content, and answer specific questions.",
      timestamp: new Date(),
    },
  ])
  const [inputValue, setInputValue] = useState("")
  const [isLoading, setIsLoading] = useState(false)
  const scrollAreaRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = () => {
    if (scrollAreaRef.current) {
      const scrollContainer = scrollAreaRef.current.querySelector("[data-radix-scroll-area-viewport]")
      if (scrollContainer) {
        scrollContainer.scrollTop = scrollContainer.scrollHeight
      }
    }
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!inputValue.trim() || isLoading) return

    if (!session?.user?.id) {
      toast.error("Please log in to query documents")
      return
    }

    const userMessage: QueryMessage = {
      id: Date.now().toString(),
      type: "user",
      content: inputValue,
      timestamp: new Date(),
    }

    setMessages((prev) => [...prev, userMessage])
    const currentQuery = inputValue
    setInputValue("")
    setIsLoading(true)

    try {
      // Use the new chat endpoint for LangChain + Gemini RAG
      const chatResponse = await fetch('http://localhost:8000/api/documents/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: new URLSearchParams({
          query: currentQuery,
          user_id: session.user.id,
        }),
      });

      if (!chatResponse.ok) {
        throw new Error(`Chat request failed: ${chatResponse.status}`);
      }

      const chatResult = await chatResponse.json();
      
      let assistantContent = ""
      let sources: string[] = []

      if (chatResult.data) {
        assistantContent = chatResult.data.answer
        sources = chatResult.data.sources || []
      } else {
        assistantContent = "I couldn't process your query. Please try again."
      }

      const assistantMessage: QueryMessage = {
        id: (Date.now() + 1).toString(),
        type: "assistant",
        content: assistantContent,
        timestamp: new Date(),
        sources: sources.length > 0 ? sources : undefined,
      }

      setMessages((prev) => [...prev, assistantMessage])
    } catch (error) {
      console.error("Query error:", error)
      
      const errorMessage: QueryMessage = {
        id: (Date.now() + 1).toString(),
        type: "assistant",
        content: "Sorry, I encountered an error while processing your query. Please try again.",
        timestamp: new Date(),
      }

      setMessages((prev) => [...prev, errorMessage])
      toast.error("Failed to process query", {
        description: error instanceof Error ? error.message : "Unknown error occurred"
      })
    } finally {
      setIsLoading(false)
    }
  }

  const formatTime = (date: Date) => {
    return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })
  }

  return (
    <div className="flex flex-col h-[600px] glass-floating glass-shimmer rounded-2xl border border-accent/20 overflow-hidden shadow-2xl">
      {/* Header */}
      <div className="flex items-center gap-3 p-6 border-b border-accent/20 glass-dark">
        <motion.div
          className="flex items-center justify-center w-10 h-10 rounded-full bg-accent/20 glass-hover"
          whileHover={{ scale: 1.1, rotate: 5 }}
          whileTap={{ scale: 0.95 }}
        >
          <Bot className="w-5 h-5 text-accent" />
        </motion.div>
        <div>
          <h3 className="font-semibold text-foreground" style={{ fontFamily: "var(--font-heading)" }}>
            AI Document Assistant
          </h3>
          <p className="text-sm text-muted-foreground">Ask questions about your documents</p>
        </div>
      </div>

      {/* Messages */}
      <ScrollArea ref={scrollAreaRef} className="flex-1 p-6">
        <div className="space-y-6">
          <AnimatePresence>
            {messages.map((message, index) => (
              <motion.div
                key={message.id}
                initial={{ opacity: 0, y: 20, scale: 0.95 }}
                animate={{ opacity: 1, y: 0, scale: 1 }}
                exit={{ opacity: 0, y: -20, scale: 0.95 }}
                transition={{
                  duration: 0.4,
                  delay: index * 0.05,
                  type: "spring",
                  stiffness: 300,
                  damping: 25,
                }}
                className={`flex gap-4 ${message.type === "user" ? "flex-row-reverse" : ""}`}
              >
                <motion.div
                  className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center glass-hover ${
                    message.type === "user" ? "bg-primary/20" : "bg-accent/20"
                  }`}
                  whileHover={{ scale: 1.1, rotate: 5 }}
                >
                  {message.type === "user" ? (
                    <User className="w-4 h-4 text-primary" />
                  ) : (
                    <Bot className="w-4 h-4 text-accent" />
                  )}
                </motion.div>

                <div className={`flex-1 max-w-[80%] ${message.type === "user" ? "text-right" : ""}`}>
                  <motion.div
                    className={`inline-block p-4 rounded-2xl glass-interactive ${
                      message.type === "user"
                        ? "bg-gradient-to-br from-primary/20 to-primary/10 text-primary-foreground ml-auto"
                        : "glass-floating text-foreground"
                    }`}
                    whileHover={{
                      scale: 1.02,
                      rotateX: 1,
                      rotateY: message.type === "user" ? -1 : 1,
                    }}
                    style={{
                      transformStyle: "preserve-3d",
                    }}
                  >
                    <p className="text-sm leading-relaxed">{message.content}</p>

                    {message.sources && (
                      <div className="mt-3 pt-3 border-t border-accent/20">
                        <div className="flex items-center gap-2 mb-2">
                          <FileText className="w-3 h-3 text-accent" />
                          <span className="text-xs text-muted-foreground">Sources:</span>
                        </div>
                        <div className="flex flex-wrap gap-1">
                          {message.sources.map((source, index) => (
                            <span key={index} className="text-xs px-2 py-1 bg-accent/10 text-accent rounded-full">
                              {source}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}
                  </motion.div>

                  <div
                    className={`flex items-center gap-1 mt-2 text-xs text-muted-foreground ${
                      message.type === "user" ? "justify-end" : ""
                    }`}
                  >
                    <Clock className="w-3 h-3" />
                    <span>{formatTime(message.timestamp)}</span>
                  </div>
                </div>
              </motion.div>
            ))}
          </AnimatePresence>

          {/* Loading indicator */}
          <AnimatePresence>
            {isLoading && (
              <motion.div
                initial={{ opacity: 0, y: 20, scale: 0.9 }}
                animate={{ opacity: 1, y: 0, scale: 1 }}
                exit={{ opacity: 0, y: -20, scale: 0.9 }}
                className="flex gap-4"
              >
                <div className="flex-shrink-0 w-8 h-8 rounded-full bg-accent/20 flex items-center justify-center glass-hover">
                  <Bot className="w-4 h-4 text-accent" />
                </div>
                <div className="glass-floating glass-shimmer p-4 rounded-2xl">
                  <div className="flex items-center gap-2">
                    <motion.div
                      animate={{ rotate: 360 }}
                      transition={{ duration: 2, repeat: Number.POSITIVE_INFINITY, ease: "linear" }}
                    >
                      <Sparkles className="w-4 h-4 text-accent" />
                    </motion.div>
                    <span className="text-sm text-muted-foreground">Analyzing your documents...</span>
                  </div>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </ScrollArea>

      {/* Input */}
      <div className="p-6 border-t border-accent/20 glass-dark">
        <form onSubmit={handleSubmit} className="flex gap-3">
          <Input
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            placeholder="Ask a question about your documents..."
            className="flex-1 glass-floating border-accent/30 focus:border-accent/50 text-foreground placeholder:text-muted-foreground"
            disabled={isLoading}
          />
          <motion.div whileHover={{ scale: 1.05 }} whileTap={{ scale: 0.95 }}>
            <Button
              type="submit"
              size="icon"
              disabled={!inputValue.trim() || isLoading}
              className="glass-purple glass-interactive text-accent border border-accent/30 hover:border-accent/50 shadow-lg"
            >
              <Send className="w-4 h-4" />
            </Button>
          </motion.div>
        </form>
      </div>
    </div>
  )
}
