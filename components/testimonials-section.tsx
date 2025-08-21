"use client"

import { motion } from "framer-motion"
import { Star, Quote } from "lucide-react"

const testimonials = [
  {
    name: "Sarah Chen",
    role: "Research Director",
    company: "TechCorp",
    content:
      "DocuMind AI has revolutionized how we process research documents. The AI insights are incredibly accurate and save us hours of manual work.",
    rating: 5,
    avatar: "/professional-woman-diverse.png",
  },
  {
    name: "Marcus Rodriguez",
    role: "Legal Analyst",
    company: "LawFirm Pro",
    content:
      "The OCR accuracy is outstanding, and the ability to query complex legal documents instantly has transformed our workflow completely.",
    rating: 5,
    avatar: "/professional-man.png",
  },
  {
    name: "Emily Watson",
    role: "Content Manager",
    company: "MediaFlow",
    content:
      "We process hundreds of documents daily. DocuMind's batch processing and intelligent categorization features are game-changers.",
    rating: 5,
    avatar: "/professional-woman-glasses.png",
  },
]

export function TestimonialsSection() {
  return (
    <section id="testimonials" className="py-24">
      <div className="container mx-auto px-4">
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
          viewport={{ once: true }}
          className="text-center mb-16"
        >
          <h2 className="text-4xl font-bold bg-gradient-to-r from-primary to-accent bg-clip-text text-transparent mb-4">
            Trusted by Professionals
          </h2>
          <p className="text-xl text-muted-foreground max-w-2xl mx-auto">
            See what our customers say about their experience with DocuMind AI
          </p>
        </motion.div>

        <div className="grid md:grid-cols-3 gap-8 max-w-6xl mx-auto">
          {testimonials.map((testimonial, index) => (
            <motion.div
              key={testimonial.name}
              initial={{ opacity: 0, y: 30 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.8, delay: index * 0.1 }}
              viewport={{ once: true }}
              whileHover={{ y: -5 }}
              className="glass-float p-6 rounded-2xl relative"
            >
              <Quote className="w-8 h-8 text-primary/50 mb-4" />

              <p className="text-foreground/90 mb-6 leading-relaxed">"{testimonial.content}"</p>

              <div className="flex items-center space-x-1 mb-4">
                {[...Array(testimonial.rating)].map((_, i) => (
                  <Star key={i} className="w-4 h-4 fill-primary text-primary" />
                ))}
              </div>

              <div className="flex items-center space-x-3">
                <img
                  src={testimonial.avatar || "/placeholder.svg"}
                  alt={testimonial.name}
                  className="w-12 h-12 rounded-full glass-border"
                />
                <div>
                  <h4 className="font-semibold">{testimonial.name}</h4>
                  <p className="text-sm text-muted-foreground">
                    {testimonial.role} at {testimonial.company}
                  </p>
                </div>
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  )
}
