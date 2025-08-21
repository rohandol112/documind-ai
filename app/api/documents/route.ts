import { type NextRequest, NextResponse } from "next/server"

// Mock document storage
const mockDocuments = [
  {
    id: "doc_1",
    name: "Business Analysis Report.pdf",
    type: "application/pdf",
    size: 2048576,
    uploadedAt: new Date("2024-01-15"),
    status: "processed",
    extractedText:
      "This comprehensive business analysis report covers market trends, competitive landscape, and strategic recommendations...",
  },
  {
    id: "doc_2",
    name: "Market Research Data.docx",
    type: "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    size: 1536000,
    uploadedAt: new Date("2024-01-14"),
    status: "processed",
    extractedText: "Market research findings indicate significant growth opportunities in emerging sectors...",
  },
  {
    id: "doc_3",
    name: "Financial Summary.xlsx",
    type: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    size: 892416,
    uploadedAt: new Date("2024-01-13"),
    status: "processed",
    extractedText: "Financial data shows positive trends in revenue growth and cost optimization initiatives...",
  },
]

export async function GET(request: NextRequest) {
  try {
    const { searchParams } = new URL(request.url)
    const limit = Number.parseInt(searchParams.get("limit") || "10")
    const offset = Number.parseInt(searchParams.get("offset") || "0")

    // Simulate database query delay
    await new Promise((resolve) => setTimeout(resolve, 200))

    const documents = mockDocuments.slice(offset, offset + limit)

    return NextResponse.json({
      success: true,
      documents,
      total: mockDocuments.length,
      limit,
      offset,
    })
  } catch (error) {
    console.error("Documents fetch error:", error)
    return NextResponse.json({ error: "Failed to fetch documents" }, { status: 500 })
  }
}

export async function DELETE(request: NextRequest) {
  try {
    const { searchParams } = new URL(request.url)
    const documentId = searchParams.get("id")

    if (!documentId) {
      return NextResponse.json({ error: "Document ID is required" }, { status: 400 })
    }

    // Simulate document deletion
    await new Promise((resolve) => setTimeout(resolve, 300))

    return NextResponse.json({
      success: true,
      message: `Document ${documentId} deleted successfully`,
    })
  } catch (error) {
    console.error("Document deletion error:", error)
    return NextResponse.json({ error: "Failed to delete document" }, { status: 500 })
  }
}
