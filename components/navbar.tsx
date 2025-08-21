"use client"

import { motion } from "framer-motion"
import { Button } from "@/components/ui/button"
import { FileText, Menu, X, LogOut, User, Upload, BarChart3 } from "lucide-react"
import { useState } from "react"
import Link from "next/link"
import { usePathname } from "next/navigation"
import { useSession, signOut } from "next-auth/react"

interface NavbarProps {
  isAuthenticated?: boolean
}

export function Navbar({ isAuthenticated: propIsAuthenticated }: NavbarProps) {
  const [isOpen, setIsOpen] = useState(false)
  const pathname = usePathname()
  const { data: session, status } = useSession()
  
  // Use session data if available, otherwise fall back to prop
  const isAuthenticated = status === "authenticated" || propIsAuthenticated

  const handleLogout = async () => {
    await signOut({ callbackUrl: "/" })
  }

  return (
    <motion.nav
      initial={{ opacity: 0, y: -20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.6 }}
      className="fixed top-0 left-0 right-0 z-50 glass-solid border-b border-white/20"
    >
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <motion.div whileHover={{ scale: 1.05 }} className="flex items-center space-x-2">
            <Link href={isAuthenticated ? "/dashboard" : "/"} className="flex items-center space-x-2">
              <div className="glass-card border-purple-400/40 p-2 rounded-lg">
                <FileText className="w-6 h-6 text-purple-400" />
              </div>
              <span className="text-xl font-bold text-white drop-shadow-lg">DocuMind AI</span>
            </Link>
          </motion.div>

          {/* Desktop Navigation */}
          <div className="hidden md:flex items-center space-x-8">
            {isAuthenticated ? (
              <>
                <Link
                  href="/dashboard"
                  className={`flex items-center space-x-2 text-white/90 hover:text-white transition-colors font-medium ${pathname === "/dashboard" ? "text-purple-300" : ""}`}
                >
                  <BarChart3 className="w-4 h-4" />
                  <span>Dashboard</span>
                </Link>
                <Link
                  href="/upload"
                  className={`flex items-center space-x-2 text-white/90 hover:text-white transition-colors font-medium ${pathname === "/upload" ? "text-purple-300" : ""}`}
                >
                  <Upload className="w-4 h-4" />
                  <span>Upload</span>
                </Link>
                <Link
                  href="/results"
                  className={`flex items-center space-x-2 text-white/90 hover:text-white transition-colors font-medium ${pathname === "/results" ? "text-purple-300" : ""}`}
                >
                  <FileText className="w-4 h-4" />
                  <span>Results</span>
                </Link>
                <Button
                  variant="outline"
                  className="border-white/40 text-white hover:bg-white/15 bg-transparent font-medium"
                >
                  <User className="w-4 h-4 mr-2" />
                  Profile
                </Button>
                <Button
                  onClick={handleLogout}
                  variant="outline"
                  className="border-red-400/40 text-red-300 hover:bg-red-400/15 bg-transparent font-medium"
                >
                  <LogOut className="w-4 h-4 mr-2" />
                  Logout
                </Button>
              </>
            ) : (
              <>
                <a href="#features" className="text-white/90 hover:text-white transition-colors font-medium">
                  Features
                </a>
                <a href="#pricing" className="text-white/90 hover:text-white transition-colors font-medium">
                  Pricing
                </a>
                <a href="#testimonials" className="text-white/90 hover:text-white transition-colors font-medium">
                  Reviews
                </a>
                <Button
                  asChild
                  variant="outline"
                  className="border-white/40 text-white hover:bg-white/15 bg-transparent font-medium"
                >
                  <Link href="/auth/login">Sign In</Link>
                </Button>
                <Button asChild className="glass-button-solid">
                  <Link href="/auth/signup">Get Started</Link>
                </Button>
              </>
            )}
          </div>

          {/* Mobile Menu Button */}
          <Button variant="ghost" size="sm" className="md:hidden text-white" onClick={() => setIsOpen(!isOpen)}>
            {isOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </Button>
        </div>

        {/* Mobile Navigation */}
        {isOpen && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            exit={{ opacity: 0, height: 0 }}
            className="md:hidden glass-card border-white/20 rounded-lg mt-2 p-4 space-y-4"
          >
            {isAuthenticated ? (
              <>
                <Link
                  href="/dashboard"
                  className="flex items-center space-x-2 text-white/90 hover:text-white transition-colors font-medium"
                >
                  <BarChart3 className="w-4 h-4" />
                  <span>Dashboard</span>
                </Link>
                <Link
                  href="/upload"
                  className="flex items-center space-x-2 text-white/90 hover:text-white transition-colors font-medium"
                >
                  <Upload className="w-4 h-4" />
                  <span>Upload</span>
                </Link>
                <Link
                  href="/results"
                  className="flex items-center space-x-2 text-white/90 hover:text-white transition-colors font-medium"
                >
                  <FileText className="w-4 h-4" />
                  <span>Results</span>
                </Link>
                <div className="flex flex-col space-y-2 pt-4 border-t border-white/20">
                  <Button
                    variant="outline"
                    className="border-white/40 text-white hover:bg-white/15 bg-transparent justify-start font-medium"
                  >
                    <User className="w-4 h-4 mr-2" />
                    Profile
                  </Button>
                  <Button
                    onClick={handleLogout}
                    variant="outline"
                    className="border-red-400/40 text-red-300 hover:bg-red-400/15 bg-transparent justify-start font-medium"
                  >
                    <LogOut className="w-4 h-4 mr-2" />
                    Logout
                  </Button>
                </div>
              </>
            ) : (
              <>
                <a href="#features" className="block text-white/90 hover:text-white transition-colors font-medium">
                  Features
                </a>
                <a href="#pricing" className="block text-white/90 hover:text-white transition-colors font-medium">
                  Pricing
                </a>
                <a href="#testimonials" className="block text-white/90 hover:text-white transition-colors font-medium">
                  Reviews
                </a>
                <div className="flex flex-col space-y-2 pt-4 border-t border-white/20">
                  <Button
                    asChild
                    variant="outline"
                    className="border-white/40 text-white hover:bg-white/15 bg-transparent font-medium"
                  >
                    <Link href="/auth/login">Sign In</Link>
                  </Button>
                  <Button asChild className="glass-button-solid">
                    <Link href="/auth/signup">Get Started</Link>
                  </Button>
                </div>
              </>
            )}
          </motion.div>
        )}
      </div>
    </motion.nav>
  )
}
