import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useStore } from '../store'
import Map from './Map'

export default function Dashboard() {
  const navigate = useNavigate()
  const {
    token,
    logout,
    searchSubscriber,
    getSubscribers,
    getAntennas,
    uploadKmz,
    importDemoSites,
    downloadDemoFile,
    searchResults,
    antennas,
    kmzUploadResult
  } = useStore()
  const [phone, setPhone] = useState('')
  const [loading, setLoading] = useState(false)
  const [activeTab, setActiveTab] = useState('tracking')
  const [kmzFile, setKmzFile] = useState(null)
  const [kmzDescription, setKmzDescription] = useState('')
  const [status, setStatus] = useState('')

  useEffect(() => {
    if (!token) {
      navigate('/login')
      return
    }
    getSubscribers()
    getAntennas()
  }, [token])

  if (!token) return null

  const handleSearch = async (e) => {
    e.preventDefault()
    if (!phone) return

    const normalized = phone.trim()
    const tgPattern = /^\+228\d{8}$/
    if (!tgPattern.test(normalized)) {
      setStatus('Format invalide. Utilise un numero togolais: +228XXXXXXXX')
      return
    }

    setLoading(true)
    setStatus('')
    await searchSubscriber(normalized)
    setLoading(false)
  }

  const handleUploadKmz = async (e) => {
    e.preventDefault()
    if (!kmzFile) {
      setStatus('Selectionne un fichier KMZ avant l’envoi.')
      return
    }

    const result = await uploadKmz(kmzFile, kmzDescription, true)
    if (result) {
      setStatus(`KMZ importe: ${result.imported_antennas} sites crees.`)
    } else {
      setStatus('Echec du televersement KMZ.')
    }
  }

  const handleImportDemo = async () => {
    const result = await importDemoSites()
    if (result) {
      setStatus(`${result.imported} sites demo importes.`)
    } else {
      setStatus('Echec de l’import demo.')
    }
  }

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <header className="relative overflow-hidden border-b border-teal-300/20 bg-[radial-gradient(circle_at_top_left,_#0f766e_0%,_#111827_40%,_#030712_100%)] text-white shadow-lg">
        <div className="absolute -right-20 -top-20 h-64 w-64 rounded-full bg-amber-300/20 blur-3xl" />
        <div className="absolute -left-24 top-16 h-52 w-52 rounded-full bg-cyan-300/10 blur-2xl" />
        <div className="container relative mx-auto flex flex-wrap items-center justify-between gap-4 px-6 py-5">
          <div>
            <p className="text-xs uppercase tracking-[0.25em] text-amber-200/90">Togo Geo Mission</p>
            <h1 className="text-2xl font-bold">Carte reseau et suivi des abonnes</h1>
          </div>
          <button
            onClick={handleLogout}
            className="rounded-full border border-red-300/30 bg-red-500/90 px-5 py-2 font-semibold transition hover:bg-red-600"
          >
            Quitter
          </button>
        </div>
      </header>

      <div className="container mx-auto px-6 py-8">
        <div className="mb-6 flex flex-wrap gap-3 rounded-2xl border border-teal-300/20 bg-slate-900/70 p-3 backdrop-blur">
          <button
            type="button"
            onClick={() => setActiveTab('tracking')}
            className={`rounded-full px-5 py-2 text-sm font-semibold transition ${
              activeTab === 'tracking' ? 'bg-teal-400 text-slate-900' : 'bg-slate-800 text-slate-200 hover:bg-slate-700'
            }`}
          >
            Radar abonnes
          </button>
          <button
            type="button"
            onClick={() => setActiveTab('kmz')}
            className={`rounded-full px-5 py-2 text-sm font-semibold transition ${
              activeTab === 'kmz' ? 'bg-amber-300 text-slate-900' : 'bg-slate-800 text-slate-200 hover:bg-slate-700'
            }`}
          >
            Televersement KMZ
          </button>
          <button
            type="button"
            onClick={() => setActiveTab('demo')}
            className={`rounded-full px-5 py-2 text-sm font-semibold transition ${
              activeTab === 'demo' ? 'bg-cyan-300 text-slate-900' : 'bg-slate-800 text-slate-200 hover:bg-slate-700'
            }`}
          >
            Pack demo Togo
          </button>
        </div>

        {status && (
          <div className="mb-6 rounded-xl border border-cyan-300/30 bg-cyan-500/10 px-4 py-3 text-sm text-cyan-100">
            {status}
          </div>
        )}

        {activeTab === 'tracking' && (
          <>
            <div className="mb-8 rounded-2xl border border-teal-300/20 bg-slate-900/70 p-6 shadow-lg">
              <h2 className="mb-4 text-xl font-bold text-teal-100">Recherche abonne (Togo)</h2>

              <form onSubmit={handleSearch} className="flex flex-col gap-3 md:flex-row">
                <input
                  type="tel"
                  value={phone}
                  onChange={(e) => setPhone(e.target.value)}
                  placeholder="Ex: +22890123456"
                  className="flex-1 rounded-lg border border-slate-600 bg-slate-950 px-4 py-2 text-slate-100 focus:border-teal-400 focus:outline-none"
                />
                <button
                  type="submit"
                  disabled={loading}
                  className="rounded-lg bg-teal-400 px-6 py-2 font-semibold text-slate-900 transition hover:bg-teal-300 disabled:bg-slate-500"
                >
                  {loading ? 'Recherche...' : 'Lancer le suivi'}
                </button>
              </form>
            </div>

            <div className="mb-8 rounded-2xl border border-slate-700 bg-slate-900/80 p-6 shadow-lg">
              <h2 className="mb-4 text-xl font-bold text-slate-100">Carte des sites et positions</h2>
              <Map searchResults={searchResults} antennas={antennas} />
            </div>
          </>
        )}

        {activeTab === 'kmz' && (
          <div className="mb-8 rounded-2xl border border-amber-200/20 bg-slate-900/80 p-6 shadow-lg">
            <h2 className="mb-4 text-xl font-bold text-amber-100">Importer des sites depuis un KMZ</h2>
            <form onSubmit={handleUploadKmz} className="grid gap-4">
              <input
                type="file"
                accept=".kmz"
                onChange={(e) => setKmzFile(e.target.files?.[0] || null)}
                className="rounded-lg border border-slate-600 bg-slate-950 px-4 py-2"
              />
              <input
                type="text"
                value={kmzDescription}
                onChange={(e) => setKmzDescription(e.target.value)}
                placeholder="Description (optionnelle)"
                className="rounded-lg border border-slate-600 bg-slate-950 px-4 py-2 text-slate-100"
              />
              <button
                type="submit"
                className="w-fit rounded-lg bg-amber-300 px-6 py-2 font-semibold text-slate-900 transition hover:bg-amber-200"
              >
                Televerser et importer
              </button>
            </form>
            {kmzUploadResult && (
              <div className="mt-4 rounded-lg border border-amber-300/30 bg-amber-300/10 p-4 text-sm">
                <p>Fichier: {kmzUploadResult.filename}</p>
                <p>Points lus: {kmzUploadResult.saved_points}</p>
                <p>Antennes creees: {kmzUploadResult.imported_antennas}</p>
              </div>
            )}
          </div>
        )}

        {activeTab === 'demo' && (
          <div className="mb-8 rounded-2xl border border-cyan-200/20 bg-slate-900/80 p-6 shadow-lg">
            <h2 className="mb-4 text-xl font-bold text-cyan-100">Fichier demo coordonnees des sites (Togo)</h2>
            <div className="flex flex-wrap gap-3">
              <button
                type="button"
                onClick={handleImportDemo}
                className="rounded-lg bg-cyan-300 px-5 py-2 font-semibold text-slate-900 transition hover:bg-cyan-200"
              >
                Importer les sites demo
              </button>
              <button
                type="button"
                onClick={() => downloadDemoFile('kmz')}
                className="rounded-lg border border-cyan-200/40 bg-slate-800 px-5 py-2 font-semibold text-cyan-100 transition hover:bg-slate-700"
              >
                Telecharger KMZ demo
              </button>
              <button
                type="button"
                onClick={() => downloadDemoFile('csv')}
                className="rounded-lg border border-cyan-200/40 bg-slate-800 px-5 py-2 font-semibold text-cyan-100 transition hover:bg-slate-700"
              >
                Telecharger CSV demo
              </button>
            </div>
          </div>
        )}

        {/* Results */}
        {searchResults && activeTab === 'tracking' && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            {/* Current Location */}
            <div className="rounded-lg border border-slate-700 bg-slate-900/80 p-6 shadow-lg">
              <h3 className="mb-4 text-lg font-bold text-slate-100">
                Position actuelle
              </h3>
              {searchResults.current_location ? (
                <div className="space-y-2 text-slate-300">
                  <p>
                    <strong>Latitude:</strong> {searchResults.current_location.latitude.toFixed(6)}
                  </p>
                  <p>
                    <strong>Longitude:</strong> {searchResults.current_location.longitude.toFixed(6)}
                  </p>
                  <p>
                    <strong>Accuracy:</strong> {searchResults.current_location.accuracy}m
                  </p>
                  <p>
                    <strong>Timestamp:</strong>{' '}
                    {new Date(searchResults.current_location.timestamp).toLocaleString()}
                  </p>
                </div>
              ) : (
                <p className="text-slate-400">Aucune position disponible</p>
              )}
            </div>

            {/* Antenna Info */}
            <div className="rounded-lg border border-slate-700 bg-slate-900/80 p-6 shadow-lg">
              <h3 className="mb-4 text-lg font-bold text-slate-100">
                Antenne connectee
              </h3>
              {searchResults.antenna ? (
                <div className="space-y-2 text-slate-300">
                  <p>
                    <strong>Name:</strong> {searchResults.antenna.name}
                  </p>
                  <p>
                    <strong>Carrier:</strong> {searchResults.antenna.carrier}
                  </p>
                  <p>
                    <strong>Coverage:</strong> {searchResults.antenna.coverage_radius}m
                  </p>
                  <p>
                    <strong>Frequency:</strong> {searchResults.antenna.frequency}
                  </p>
                </div>
              ) : (
                <p className="text-slate-400">Aucune antenne disponible</p>
              )}
            </div>

            {/* Subscriber Info */}
            <div className="rounded-lg border border-slate-700 bg-slate-900/80 p-6 shadow-lg md:col-span-2">
              <h3 className="mb-4 text-lg font-bold text-slate-100">
                Informations abonne
              </h3>
              <div className="grid grid-cols-2 gap-4 text-slate-300">
                <div>
                  <p>
                    <strong>Name:</strong> {searchResults.subscriber.name}
                  </p>
                  <p>
                    <strong>Phone:</strong> {searchResults.subscriber.phone_number}
                  </p>
                </div>
                <div>
                  <p>
                    <strong>Carrier:</strong> {searchResults.subscriber.carrier}
                  </p>
                  <p>
                    <strong>Created:</strong>{' '}
                    {new Date(searchResults.subscriber.created_at).toLocaleDateString()}
                  </p>
                </div>
              </div>
            </div>

            {/* Location History */}
            <div className="rounded-lg border border-slate-700 bg-slate-900/80 p-6 shadow-lg md:col-span-2">
              <h3 className="mb-4 text-lg font-bold text-slate-100">
                Historique des positions
              </h3>
              <div className="overflow-x-auto">
                <table className="w-full text-sm text-slate-300">
                  <thead className="border-b border-slate-700 bg-slate-800">
                    <tr>
                      <th className="px-4 py-2 text-left">Timestamp</th>
                      <th className="px-4 py-2 text-left">Latitude</th>
                      <th className="px-4 py-2 text-left">Longitude</th>
                      <th className="px-4 py-2 text-left">Accuracy</th>
                    </tr>
                  </thead>
                  <tbody>
                    {searchResults.location_history && searchResults.location_history.map((loc) => (
                      <tr key={loc.id} className="border-b border-slate-800 hover:bg-slate-800/60">
                        <td className="px-4 py-2">
                          {new Date(loc.timestamp).toLocaleString()}
                        </td>
                        <td className="px-4 py-2">{loc.latitude.toFixed(6)}</td>
                        <td className="px-4 py-2">{loc.longitude.toFixed(6)}</td>
                        <td className="px-4 py-2">{loc.accuracy}m</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
