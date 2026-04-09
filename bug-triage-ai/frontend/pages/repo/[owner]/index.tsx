import { useRouter } from 'next/router'

export default function RepoOwner() {
  const router = useRouter()
  const { owner } = router.query

  return (
    <div className="min-h-screen bg-gray-100 flex items-center justify-center">
      <div className="text-xl text-gray-600">Loading repository...</div>
    </div>
  )
}
