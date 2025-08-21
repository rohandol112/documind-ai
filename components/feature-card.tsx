"use client"

import { motion } from "framer-motion"
import type { ReactNode } from "react"

interface FeatureCardProps {
  icon: ReactNode
  title: string
  description: string
  delay?: number
}

export function FeatureCard({ icon, title, description, delay = 0 }: FeatureCardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 30, rotateX: -10 }}
      animate={{ opacity: 1, y: 0, rotateX: 0 }}
      transition={{
        duration: 0.6,
        delay,
        type: "spring",
        stiffness: 300,
        damping: 25,
      }}
      whileHover={{
        y: -8,
        scale: 1.03,
        rotateX: 2,
        rotateY: 2,
      }}
      className="glass-floating glass-hover glass-particles rounded-2xl p-8 text-center transition-all duration-500 shadow-xl"
      style={{
        transformStyle: "preserve-3d",
        perspective: "1000px",
      }}
    >
      <motion.div
        whileHover={{
          scale: 1.15,
          rotate: 8,
          rotateX: 5,
        }}
        transition={{ type: "spring", stiffness: 400, damping: 20 }}
        className="inline-flex items-center justify-center w-16 h-16 rounded-full bg-gradient-to-br from-accent/30 to-primary/20 text-accent mb-6 glass-hover shadow-lg"
        style={{
          transformStyle: "preserve-3d",
        }}
      >
        {icon}
      </motion.div>

      <h3 className="text-xl font-semibold mb-4 text-foreground" style={{ fontFamily: "var(--font-heading)" }}>
        {title}
      </h3>

      <p className="text-muted-foreground leading-relaxed">{description}</p>
    </motion.div>
  )
}
