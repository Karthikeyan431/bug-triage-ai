import { useState, useEffect } from 'react'
import Link from 'next/link'
import axios from 'axios'

interface Stats {
  total: number
  critical: number
  medium: number
  low: number
}

interface Issue {
  id: number
  repository: string
  commit_id: string
  file_name: string | null
  issue_description: string | null
  severity: string
  fix_plan: string | null
  developer_email: string | null
  status: string
  created_at: string
}

interface Commit {
  id: number
  repo_name: string
  commit_hash: string
  author: string | null
  message: string | null
  created_at: string
}

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api'

export default function Dashboard() {
  const [stats, setStats] = useState<Stats>({ total: 0, critical: 0, medium: 0, low: 0 })
  const [issues, setIssues] = useState<Issue[]>([])
  const [commits, setCommits] = useState<Commit[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchData()
  }, [])

  const fetchData = async () => {
    try {
      const [statsRes, issuesRes, commitsRes] = await Promise.all([
        axios.get(`${API_URL}/stats`),
        axios.get(`${API_URL}/issues`),
        axios.get(`${API_URL}/commits`)
      ])
      setStats(statsRes.data)
      setIssues(issuesRes.data)
      setCommits(commitsRes.data)
    } catch (error) {
      console.error('Error fetching data:', error)
    } finally {
      setLoading(false)
    }
  }

  const getSeverityColor = (severity: string) => {
    switch (severity.toLowerCase()) {
      case 'critical': return 'bg-red-600'
      case 'medium': return 'bg-yellow-500'
      case 'low': return 'bg-green-500'
      default: return 'bg-gray-500'
    }
  }

  const getStatusColor = (status: string) => {
    switch (status.toLowerCase()) {
      case 'open': return 'text-red-600'
      case 'resolved': return 'text-green-600'
      case 'in_progress': return 'text-yellow-600'
      default: return 'text-gray-600'
    }
  }

  const formatDate = (dateStr: string) => {
    const date = new Date(dateStr)
    return date.toLocaleDateString() + ' ' + date.toLocaleTimeString()
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-100">
        <div className="text-xl text-gray-600">Loading...</div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-100">
      <header className="bg-blue-800 text-white shadow-lg">
        <div className="max-w-7xl mx-auto px-4 py-6">
          <h1 className="text-3xl font-bold">Bug Triage AI Dashboard</h1>
          <p className="text-blue-200 mt-2">Automated vulnerability detection and classification</p>
          <div className="mt-4 flex gap-4">
            <Link href="/commits" className="bg-blue-600 hover:bg-blue-500 px-4 py-2 rounded-lg text-sm font-medium">
              View All Commits
            </Link>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="bg-white rounded-lg shadow-md p-6">
            <div className="text-gray-500 text-sm font-medium">Total Issues</div>
            <div className="text-4xl font-bold text-gray-800 mt-2">{stats.total}</div>
          </div>
          <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-red-600">
            <div className="text-gray-500 text-sm font-medium">Critical</div>
            <div className="text-4xl font-bold text-red-600 mt-2">{stats.critical}</div>
          </div>
          <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-yellow-500">
            <div className="text-gray-500 text-sm font-medium">Medium</div>
            <div className="text-4xl font-bold text-yellow-600 mt-2">{stats.medium}</div>
          </div>
          <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-green-500">
            <div className="text-gray-500 text-sm font-medium">Low</div>
            <div className="text-4xl font-bold text-green-600 mt-2">{stats.low}</div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-xl font-bold text-gray-800 mb-4">Recent Commits</h2>
            <div className="space-y-4">
              {commits.length === 0 ? (
                <p className="text-gray-500">No commits yet</p>
              ) : (
                commits.slice(0, 5).map((commit) => (
                  <div key={commit.id} className="border-b border-gray-200 pb-3">
                    <div className="font-medium text-gray-800">{commit.repo_name}</div>
                    <div className="text-sm text-gray-500 font-mono">{commit.commit_hash.substring(0, 7)}</div>
                    <div className="text-sm text-gray-600 mt-1">{commit.author}</div>
                    <div className="text-xs text-gray-400 mt-1">{formatDate(commit.created_at)}</div>
                  </div>
                ))
              )}
            </div>
          </div>

          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-xl font-bold text-gray-800 mb-4">Issues by Severity</h2>
            <div className="space-y-4">
              <div>
                <div className="flex justify-between mb-1">
                  <span className="text-gray-600">Critical</span>
                  <span className="font-semibold text-red-600">{stats.critical}</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div className="bg-red-600 h-2 rounded-full" style={{ width: `${stats.total ? (stats.critical / stats.total) * 100 : 0}%` }}></div>
                </div>
              </div>
              <div>
                <div className="flex justify-between mb-1">
                  <span className="text-gray-600">Medium</span>
                  <span className="font-semibold text-yellow-600">{stats.medium}</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div className="bg-yellow-500 h-2 rounded-full" style={{ width: `${stats.total ? (stats.medium / stats.total) * 100 : 0}%` }}></div>
                </div>
              </div>
              <div>
                <div className="flex justify-between mb-1">
                  <span className="text-gray-600">Low</span>
                  <span className="font-semibold text-green-600">{stats.low}</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div className="bg-green-500 h-2 rounded-full" style={{ width: `${stats.total ? (stats.low / stats.total) * 100 : 0}%` }}></div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div className="mt-8 bg-white rounded-lg shadow-md p-6">
          <h2 className="text-xl font-bold text-gray-800 mb-4">Issues Table</h2>
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Repository</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Commit</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">File</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Severity</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Created</th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {issues.length === 0 ? (
                  <tr>
                    <td colSpan={6} className="px-6 py-4 text-center text-gray-500">No issues found</td>
                  </tr>
                ) : (
                  issues.map((issue) => {
                    const [owner, repo] = issue.repository.split('/')
                    return (
                      <tr key={issue.id} className="hover:bg-gray-50">
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                          <Link href={`/repo/${owner}/${repo}`} className="text-blue-600 hover:text-blue-800 hover:underline">
                            {issue.repository}
                          </Link>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm font-mono text-gray-500">{issue.commit_id.substring(0, 7)}</td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{issue.file_name || '-'}</td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <span className={`px-2 py-1 text-xs font-semibold rounded text-white ${getSeverityColor(issue.severity)}`}>
                            {issue.severity.toUpperCase()}
                          </span>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                          <span className={getStatusColor(issue.status)}>{issue.status}</span>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{formatDate(issue.created_at)}</td>
                      </tr>
                    )
                  })
                )}
              </tbody>
            </table>
          </div>
        </div>
      </main>

      <footer className="bg-gray-800 text-white mt-8 py-6">
        <div className="max-w-7xl mx-auto px-4 text-center">
          <p className="text-gray-400">Bug Triage AI Agent - Automated vulnerability detection system</p>
        </div>
      </footer>
    </div>
  )
}