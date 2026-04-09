import { useState, useEffect } from 'react'
import Link from 'next/link'
import axios from 'axios'

interface Commit {
  id: number
  repo_name: string
  commit_hash: string
  author: string | null
  message: string | null
  created_at: string
}

interface CommitDetail {
  id: number
  repo_name: string
  commit_hash: string
  author: string | null
  message: string | null
  created_at: string
  files: FileAnalysis[]
  files_analyzed: number
  has_issues: boolean
}

interface FileAnalysis {
  id: number
  commit_id: number
  file_name: string
  total_issues: number
  severity: string
  fix_plan: string | null
  status: string
}

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api'

export default function CommitsPage() {
  const [commits, setCommits] = useState<Commit[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedCommit, setSelectedCommit] = useState<CommitDetail | null>(null)
  const [detailLoading, setDetailLoading] = useState(false)

  useEffect(() => {
    fetchCommits()
  }, [])

  const fetchCommits = async () => {
    try {
      const response = await axios.get(`${API_URL}/commits`)
      setCommits(response.data)
    } catch (error) {
      console.error('Error fetching commits:', error)
    } finally {
      setLoading(false)
    }
  }

  const fetchCommitDetail = async (commitId: number) => {
    try {
      setDetailLoading(true)
      const response = await axios.get(`${API_URL}/commits/${commitId}`)
      setSelectedCommit(response.data)
    } catch (error) {
      console.error('Error fetching commit detail:', error)
    } finally {
      setDetailLoading(false)
    }
  }

  const formatDate = (dateStr: string) => {
    if (!dateStr) return '-'
    const date = new Date(dateStr)
    return date.toLocaleDateString() + ' ' + date.toLocaleTimeString()
  }

  const getSeverityColor = (severity: string) => {
    switch (severity.toLowerCase()) {
      case 'critical': return 'bg-red-600'
      case 'high': return 'bg-orange-500'
      case 'medium': return 'bg-yellow-500'
      case 'low': return 'bg-green-500'
      default: return 'bg-gray-400'
    }
  }

  const parseFixPlan = (fixPlan: string | null): string[] => {
    if (!fixPlan) return []
    try {
      return JSON.parse(fixPlan)
    } catch {
      return []
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-100">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-100">
      <header className="bg-gradient-to-r from-blue-800 to-blue-900 text-white shadow-lg">
        <div className="max-w-7xl mx-auto px-4 py-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold">Commits</h1>
              <p className="text-blue-200 mt-1">All commit analysis results</p>
            </div>
            <Link href="/" className="bg-blue-700 hover:bg-blue-600 px-4 py-2 rounded-lg text-sm">
              ← Dashboard
            </Link>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8">
        {commits.length === 0 ? (
          <div className="bg-white rounded-lg shadow-md p-12 text-center">
            <div className="text-gray-400 text-6xl mb-4">📭</div>
            <h3 className="text-xl font-semibold text-gray-600 mb-2">No commits yet</h3>
            <p className="text-gray-500">Push commits to your repository to see them here</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-1">
              <div className="bg-white rounded-lg shadow-md overflow-hidden">
                <div className="p-4 bg-gray-50 border-b">
                  <h2 className="text-lg font-semibold text-gray-800">
                    All Commits ({commits.length})
                  </h2>
                </div>
                <div className="divide-y divide-gray-200 max-h-[70vh] overflow-y-auto">
                  {commits.map((commit) => (
                    <button
                      key={commit.id}
                      onClick={() => fetchCommitDetail(commit.id)}
                      className={`w-full text-left p-4 hover:bg-blue-50 transition-colors ${
                        selectedCommit?.id === commit.id ? 'bg-blue-50 border-l-4 border-blue-600' : ''
                      }`}
                    >
                      <div className="flex items-start justify-between">
                        <div className="flex-1 min-w-0">
                          <p className="text-sm font-mono text-gray-800 truncate">
                            {commit.commit_hash.substring(0, 7)}
                          </p>
                          <p className="text-sm text-gray-600 truncate mt-1">
                            {commit.message || 'No message'}
                          </p>
                          <div className="flex items-center mt-2 text-xs text-gray-500">
                            <span>{commit.author || 'Unknown'}</span>
                            <span className="mx-2">•</span>
                            <span>{formatDate(commit.created_at)}</span>
                          </div>
                        </div>
                      </div>
                    </button>
                  ))}
                </div>
              </div>
            </div>

            <div className="lg:col-span-2">
              {detailLoading ? (
                <div className="bg-white rounded-lg shadow-md p-12 flex items-center justify-center">
                  <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-blue-600"></div>
                </div>
              ) : selectedCommit ? (
                <div className="bg-white rounded-lg shadow-md overflow-hidden">
                  <div className="p-6 bg-gradient-to-r from-gray-50 to-gray-100 border-b">
                    <div className="flex items-start justify-between">
                      <div>
                        <h2 className="text-2xl font-bold text-gray-800">Commit Details</h2>
                        <p className="text-sm text-gray-500 mt-1">ID: {selectedCommit.id}</p>
                      </div>
                      <span className={`px-3 py-1 rounded-full text-sm font-semibold text-white ${
                        selectedCommit.has_issues ? 'bg-red-500' : 'bg-green-500'
                      }`}>
                        {selectedCommit.has_issues ? 'Issues Found' : 'Clean'}
                      </span>
                    </div>
                  </div>

                  <div className="p-6 border-b">
                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <p className="text-sm text-gray-500">Repository</p>
                        <p className="font-medium text-gray-800">{selectedCommit.repo_name}</p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-500">Commit Hash</p>
                        <p className="font-mono text-gray-800">{selectedCommit.commit_hash.substring(0, 7)}</p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-500">Author</p>
                        <p className="font-medium text-gray-800">{selectedCommit.author || 'Unknown'}</p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-500">Files Analyzed</p>
                        <p className="font-medium text-gray-800">{selectedCommit.files_analyzed}</p>
                      </div>
                    </div>
                    <div className="mt-4">
                      <p className="text-sm text-gray-500">Message</p>
                      <p className="text-gray-800 mt-1">{selectedCommit.message || 'No message'}</p>
                    </div>
                  </div>

                  <div className="p-6">
                    <h3 className="text-lg font-semibold text-gray-800 mb-4">
                      Files Analysis ({selectedCommit.files.length})
                    </h3>

                    {selectedCommit.files.length === 0 ? (
                      <div className="text-center py-8 text-gray-500">
                        No files were analyzed
                      </div>
                    ) : selectedCommit.files.every(f => f.total_issues === 0) ? (
                      <div className="bg-green-50 border border-green-200 rounded-lg p-8 text-center">
                        <div className="text-4xl mb-3">✅</div>
                        <h4 className="text-lg font-semibold text-green-800">No issues detected</h4>
                        <p className="text-green-600 mt-1">
                          All {selectedCommit.files.length} files passed security analysis
                        </p>
                      </div>
                    ) : (
                      <div className="space-y-4">
                        {selectedCommit.files.map((file) => (
                          <div
                            key={file.id}
                            className={`border rounded-lg overflow-hidden ${
                              file.total_issues > 0 ? 'border-red-300' : 'border-gray-200'
                            }`}
                          >
                            <div className={`px-4 py-3 ${
                              file.total_issues > 0 ? 'bg-red-50' : 'bg-gray-50'
                            }`}>
                              <div className="flex items-center justify-between">
                                <p className="font-medium text-gray-800">{file.file_name}</p>
                                <div className="flex items-center gap-2">
                                  {file.total_issues > 0 ? (
                                    <>
                                      <span className={`px-2 py-1 text-xs font-semibold rounded text-white ${getSeverityColor(file.severity)}`}>
                                        {file.severity.toUpperCase()}
                                      </span>
                                      <span className="text-sm text-red-600 font-medium">
                                        {file.total_issues} issue{file.total_issues > 1 ? 's' : ''}
                                      </span>
                                    </>
                                  ) : (
                                    <span className="px-2 py-1 text-xs font-semibold rounded text-white bg-green-500">
                                      CLEAN
                                    </span>
                                  )}
                                </div>
                              </div>
                            </div>
                            {file.total_issues > 0 && (
                              <div className="p-4">
                                {file.fix_plan && parseFixPlan(file.fix_plan).length > 0 && (
                                  <div>
                                    <p className="text-sm font-medium text-gray-700 mb-2">Fix Plan:</p>
                                    <ul className="list-disc list-inside text-sm text-gray-600 space-y-1">
                                      {parseFixPlan(file.fix_plan).map((step, idx) => (
                                        <li key={idx}>{step}</li>
                                      ))}
                                    </ul>
                                  </div>
                                )}
                              </div>
                            )}
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              ) : (
                <div className="bg-white rounded-lg shadow-md p-12 text-center text-gray-500">
                  Select a commit to view details
                </div>
              )}
            </div>
          </div>
        )}
      </main>

      <footer className="bg-gray-800 text-white mt-8 py-6">
        <div className="max-w-7xl mx-auto px-4 text-center">
          <p className="text-gray-400">Bug Triage AI Agent - Enterprise Bug Tracking System</p>
        </div>
      </footer>
    </div>
  )
}