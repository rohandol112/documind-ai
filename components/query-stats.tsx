"use client"

import type React from "react"

import { motion } from "framer-motion"
import { MessageSquare, FileText, Clock, TrendingUp } from "lucide-react"

interface StatCardProps {
  icon: React.ReactNode
  label: string
  value: string
  delay?: number
}

function StatCard({ icon, label, value, delay = 0 }: StatCardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay }}
      className="glass-purple rounded-xl p-4 text-center"
    >
      <div className="flex items-center justify-center w-10 h-10 rounded-full bg-accent/20 text-accent mx-auto mb-3">
        {icon}
      </div>
      <div className="text-2xl font-bold text-foreground mb-1">{value}</div>
      <div className="text-sm text-muted-foreground">{label}</div>
    </motion.div>
  )
}

export function QueryStats() {
  return (
    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
      <StatCard icon={<MessageSquare className="w-5 h-5" />} label="Queries Today" value="24" delay={0.1} />
      <StatCard icon={<FileText className="w-5 h-5" />} label="Documents Processed" value="12" delay={0.2} />
      <StatCard icon={<Clock className="w-5 h-5" />} label="Avg Response Time" value="1.2s" delay={0.3} />
      <StatCard icon={<TrendingUp className="w-5 h-5" />} label="Accuracy Rate" value="98%" delay={0.4} />
    </div>
  )
}
