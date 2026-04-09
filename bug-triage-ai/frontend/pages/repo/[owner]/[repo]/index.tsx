import { useState, useEffect } from 'react'
import { useRouter } from 'next/router'
import Link from 'next/link'
import axios from 'axios'

interface RepoStats {
  repo: string
  total_commits: number
  total_issues: number
  severity: {
    critical: number
    high: number
    medium: number
    low: number
  }
}

interface Commit {
  id: number
  repo_name: string
  commit_hash: string
  author: string | null
  message: string | null
  created_at: string
}

interface Issue {
  id: number
  commit_id: string
  file_name: string | null
  issue_description: string | null
  severity: string
  status: string
  created_at: string
}

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api'

export default function RepoDashboard() {
  const router = useRouter()
  const { owner, repo } = router.query

  const [stats, setStats] = useState<RepoStats | null>(null)
  const [commits, setCommits] = useState<Commit[]>([])
  const [issues, setIssues] = useState<Issue[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    if (owner && repo) {
      fetchData()
    }
  }, [owner, repo])

  const fetchData = async () => {
    try {
      setLoading(true)
      const repoName = `${owner}/${repo}`
      
      const [statsRes, commitsRes, issuesRes] = await Promise.all([
        axios.get(`${API_URL}/repo/${owner}/${repo}`),
        axios.get(`${API_URL}/repo/${owner}/${repo}/commits`),
        axios.get(`${API_URL}/repo/${owner}/${repo}/issues`)
      ])
      
      setStats(statsRes.data)
      setCommits(commitsRes.data)
      setIssues(issuesRes.data)
    } catch (err) {
      console.error('Error fetching repo data:', err)
      setError('Failed to load repository data')
    } finally {
      setLoading(false)
    }
  }

  const getSeverityColor = (severity: string) => {
    switch (severity.toLowerCase()) {
      case 'critical': return 'bg-red-600'
      case 'high': return 'bg-orange-500'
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
    if (!dateStr) return '-'
    const date = new Date(dateStr)
    return date.toLocaleDateString() + ' ' + date.toLocaleTimeString()
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-100">
        <div className="text-xl text-gray-600">Loading repository...</div>
      </div>
    )
  }

  if (error || !stats) {
    return (
      <div className="min-h-screen bg-gray-100">
        <header className="bg-blue-800 text-white shadow-lg">
          <div className="max-w-7xl mx-auto px-4 py-6">
            <div className="flex items-center">
              <Link href="/" className="text-blue-200 hover:text-white mr-4">← Back</Link>
              <h1 className="text-3xl font-bold">Repository Not Found</h1>
            </div>
          </div>
        </header>
        <main className="max-w-7xl mx-auto px-4 py-8">
          <div className="bg-white rounded-lg shadow-md p-6">
            <p className="text-gray-600">{error || 'Repository not found'}</p>
          </div>
        </main>
      </div>
    )
  }

  const repoFullName = `${owner}/${repo}`

  return (
    <div className="min-h-screen bg-gray-100">
      <header className="bg-blue-800 text-white shadow-lg">
        <div className="max-w-7xl mx-auto px-4 py-6">
          <div className="flex items-center">
            <Link href="/" className="text-blue-200 hover:text-white mr-4">← Back</Link>
            <div>
              <h1 className="text-3xl font-bold">{repoFullName}</h1>
              <p className="text-blue-200 mt-2">Repository Overview</p>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="bg-white rounded-lg shadow-md p-6">
            <div className="text-gray-500 text-sm font-medium">Total Commits</div>
            <div className="text-4xl font-bold text-gray-800 mt-2">{stats.total_commits}</div>
          </div>
          <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-blue-600">
            <div className="text-gray-500 text-sm font-medium">Total Issues</div>
            <div className="text-4xl font-bold text-blue-600 mt-2">{stats.total_issues}</div>
          </div>
          <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-red-600">
            <div className="text-gray-500 text-sm font-medium">Critical</div>
            <div className="text-4xl font-bold text-red-600 mt-2">{stats.severity.critical}</div>
          </div>
          <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-orange-500">
            <div className="text-gray-500 text-sm font-medium">High</div>
            <div className="text-4xl font-bold text-orange-600 mt-2">{stats.severity.high}</div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
          <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-yellow-500">
            <div className="text-gray-500 text-sm font-medium">Medium</div>
            <div className="text-4xl font-bold text-yellow-600 mt-2">{stats.severity.medium}</div>
          </div>
          <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-green-500">
            <div className="text-gray-500 text-sm font-medium">Low</div>
            <div className="text-4xl font-bold text-green-600 mt-2">{stats.severity.low}</div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-xl font-bold text-gray-800 mb-4">Recent Commits</h2>
            <div className="space-y-4">
              {commits.length === 0 ? (
                <p className="text-gray-500">No commits yet</p>
              ) : (
                commits.slice(0, 5).map((commit) => (
                  <div key={commit.id} className="border-b border-gray-200 pb-3">
                    <div className="font-medium text-gray-800 font-mono">{commit.commit_hash.substring(0, 7)}</div>
                    <div className="text-sm text-gray-600 mt-1">{commit.author || 'Unknown'}</div>
                    <div className="text-sm text-gray-500 mt-1">{commit.message || 'No message'}</div>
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
                  <span className="font-semibold text-red-600">{stats.severity.critical}</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div className="bg-red-600 h-2 rounded-full" style={{ width: `${stats.total_issues ? (stats.severity.critical / stats.total_issues) * 100 : 0}%` }}></div>
                </div>
              </div>
              <div>
                <div className="flex justify-between mb-1">
                  <span className="text-gray-600">High</span>
                  <span className="font-semibold text-orange-600">{stats.severity.high}</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div className="bg-orange-500 h-2 rounded-full" style={{ width: `${stats.total_issues ? (stats.severity.high / stats.total_issues) * 100 : 0}%` }}></div>
                </div>
              </div>
              <div>
                <div className="flex justify-between mb-1">
                  <span className="text-gray-600">Medium</span>
                  <span className="font-semibold text-yellow-600">{stats.severity.medium}</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div className="bg-yellow-500 h-2 rounded-full" style={{ width: `${stats.total_issues ? (stats.severity.medium / stats.total_issues) * 100 : 0}%` }}></div>
                </div>
              </div>
              <div>
                <div className="flex justify-between mb-1">
                  <span className="text-gray-600">Low</span>
                  <span className="font-semibold text-green-600">{stats.severity.low}</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div className="bg-green-500 h-2 rounded-full" style={{ width: `${stats.total_issues ? (stats.severity.low / stats.total_issues) * 100 : 0}%` }}></div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-xl font-bold text-gray-800 mb-4">Issues Table</h2>
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Commit</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">File</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Description</th>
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
                  issues.map((issue) => (
                    <tr key={issue.id} className="hover:bg-gray-50">
                      <td className="px-6 py-4 whitespace-nowrap text-sm font-mono text-gray-500">{issue.commit_id.substring(0, 7)}</td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{issue.file_name || '-'}</td>
                      <td className="px-6 py-4 text-sm text-gray-500 max-w-xs truncate">{issue.issue_description || '-'}</td>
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
                  ))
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
