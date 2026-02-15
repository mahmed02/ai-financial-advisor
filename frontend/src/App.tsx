import { useState, type FormEvent } from 'react'

interface Result {
  final_state: string
  actions: string[]
  rules_fired: string[]
}

const fields = [
  { name: 'monthly_take_home', label: 'Monthly Take-Home Pay', placeholder: '6000' },
  { name: 'monthly_expenses', label: 'Monthly Expenses', placeholder: '4500' },
  { name: 'total_debt', label: 'Total Debt', placeholder: '42000' },
  { name: 'non_retirement_assets', label: 'Non-Retirement Assets', placeholder: '8000' },
  { name: 'emergency_fund_months', label: 'Emergency Fund (months)', placeholder: '0' },
] as const

export default function App() {
  const [values, setValues] = useState<Record<string, string>>({})
  const [result, setResult] = useState<Result | null>(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const submit = async (e: FormEvent) => {
    e.preventDefault()
    setError('')
    setResult(null)
    setLoading(true)

    const body: Record<string, number> = {}
    for (const f of fields) {
      const v = values[f.name]
      if (v === undefined || v === '') { setError(`${f.label} is required`); setLoading(false); return }
      const n = Number(v)
      if (isNaN(n) || n < 0) { setError(`${f.label} must be a non-negative number`); setLoading(false); return }
      body[f.name] = n
    }

    try {
      const res = await fetch('/api/evaluate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      })
      if (!res.ok) {
        const data = await res.json().catch(() => null)
        throw new Error(data?.detail?.[0]?.msg ?? data?.detail ?? `Error ${res.status}`)
      }
      setResult(await res.json())
    } catch (err: any) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const stateColor: Record<string, string> = {
    'Budget Stabilization': 'bg-red-100 text-red-800',
    'Debt Elimination': 'bg-orange-100 text-orange-800',
    'Emergency Fund': 'bg-yellow-100 text-yellow-800',
    'Wealth Building': 'bg-blue-100 text-blue-800',
    'Optimization': 'bg-green-100 text-green-800',
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8 px-4">
      <div className="max-w-2xl mx-auto">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Financial Planning Engine</h1>
        <p className="text-gray-500 mb-8">Enter your financial snapshot to get a personalized action plan.</p>

        <form onSubmit={submit} className="bg-white rounded-xl shadow p-6 space-y-4">
          {fields.map(f => (
            <div key={f.name}>
              <label className="block text-sm font-medium text-gray-700 mb-1">{f.label}</label>
              <input
                type="number"
                step="any"
                min="0"
                placeholder={f.placeholder}
                value={values[f.name] ?? ''}
                onChange={e => setValues(v => ({ ...v, [f.name]: e.target.value }))}
                className="w-full rounded-lg border border-gray-300 px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          ))}
          <button
            type="submit"
            disabled={loading}
            className="w-full bg-blue-600 text-white font-semibold py-2.5 rounded-lg hover:bg-blue-700 disabled:opacity-50 transition"
          >
            {loading ? 'Evaluating…' : 'Evaluate'}
          </button>
        </form>

        {error && (
          <div className="mt-6 bg-red-50 border border-red-200 text-red-700 rounded-xl p-4">{error}</div>
        )}

        {result && (
          <div className="mt-6 bg-white rounded-xl shadow p-6 space-y-4">
            <div>
              <span className="text-sm text-gray-500">Current Stage</span>
              <div className="mt-1">
                <span className={`inline-block px-3 py-1 rounded-full text-sm font-semibold ${stateColor[result.final_state] ?? 'bg-gray-100 text-gray-800'}`}>
                  {result.final_state}
                </span>
              </div>
            </div>
            <div>
              <span className="text-sm text-gray-500">Recommended Actions</span>
              <ol className="mt-1 list-decimal list-inside space-y-1 text-gray-800">
                {result.actions.map((a, i) => <li key={i}>{a}</li>)}
              </ol>
            </div>
            <div>
              <span className="text-sm text-gray-500">Rules Fired</span>
              <div className="mt-1 flex flex-wrap gap-2">
                {result.rules_fired.map(r => (
                  <span key={r} className="bg-gray-100 text-gray-600 text-xs px-2 py-1 rounded">{r}</span>
                ))}
              </div>
            </div>
          </div>
        )}

        <p className="mt-8 text-xs text-gray-400 text-center">
          This tool provides general financial guidance based on predefined rules. It is not personalized financial advice.
        </p>
      </div>
    </div>
  )
}
