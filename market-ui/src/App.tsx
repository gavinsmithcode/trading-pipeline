import { useEffect, useState } from 'react';
import {
  CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from 'recharts';

// The shape of one row from the API. TypeScript checks every use of it.
type PricePoint = {
  date: string;
  close: number;
  ma_7d: number | null;
  ma_30d: number | null;
};

const SYMBOLS = ['SPY', 'AAPL', 'TLT'] as const;
const API_BASE = 'http://localhost:8000';

export default function App() {
  const [symbol, setSymbol] = useState<(typeof SYMBOLS)[number]>('SPY');
  const [data, setData] = useState<PricePoint[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    setLoading(true);
    setError(null);
    fetch(`${API_BASE}/prices/${symbol}`)
      .then((response) => {
        if (!response.ok) throw new Error(`API returned ${response.status}`);
        return response.json() as Promise<PricePoint[]>;
      })
      .then(setData)
      .catch((err: Error) => setError(err.message))
      .finally(() => setLoading(false));
  }, [symbol]);

  return (
    <main style={{ fontFamily: 'system-ui, sans-serif', maxWidth: 960, margin: '2rem auto' }}>
      <h1>Price and moving averages</h1>
      <label>
        Symbol{' '}
        <select value={symbol} onChange={(e) => setSymbol(e.target.value as typeof symbol)}>
          {SYMBOLS.map((s) => <option key={s} value={s}>{s}</option>)}
        </select>
      </label>

      {error && <p style={{ color: 'crimson' }}>Could not load data: {error}</p>}
      {loading && <p>Loading…</p>}

      <div style={{ height: 420, marginTop: '1rem' }}>
        <ResponsiveContainer>
          <LineChart data={data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="date" minTickGap={40} />
            <YAxis domain={['auto', 'auto']} />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey="close" name="Close" dot={false} />
            <Line type="monotone" dataKey="ma_7d" name="7-day average" dot={false} strokeDasharray="4 2" />
            <Line type="monotone" dataKey="ma_30d" name="30-day average" dot={false} strokeDasharray="8 4" />
          </LineChart>
        </ResponsiveContainer>
      </div>
      <p style={{ color: '#666' }}>Delayed free data for learning only. Not investment advice.</p>
    </main>
  );
}