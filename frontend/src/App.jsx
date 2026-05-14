import { useEffect, useMemo, useState } from 'react'
import Galaxy from './components/Galaxy'

const App = () => {
  const apiBase = useMemo(
    () => import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000',
    [],
  )

  const [solarFlares, setSolarFlares] = useState([])
  const [geomagneticStorms, setGeomagneticStorms] = useState([])
  const [analysis, setAnalysis] = useState(null)
  const [predictionInput, setPredictionInput] = useState({
    xray_flux: '0.00012',
    sunspot_count: '155',
    flare_intensity: '6.4',
  })
  const [predictionResult, setPredictionResult] = useState(null)
  const [predictionLoading, setPredictionLoading] = useState(false)
  const [predictionError, setPredictionError] = useState('')
  const [trainingFile, setTrainingFile] = useState(null)
  const [trainingLoading, setTrainingLoading] = useState(false)
  const [trainingError, setTrainingError] = useState('')
  const [trainingResult, setTrainingResult] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [workflowInput, setWorkflowInput] = useState({
    solar_flare_class: 'M5.6',
    xray_flux: 1.2e-5,
    sunspot_count: 150,
    cme_speed: 1500,
    cme_direction: 'yes',
  })
  const [workflowResult, setWorkflowResult] = useState(null)
  const [workflowLoading, setWorkflowLoading] = useState(false)
  const [workflowError, setWorkflowError] = useState('')
  const [reasoningInput, setReasoningInput] = useState({
    flare_intensity: 0.5,
    geomagnetic_risk: 0.6,
    cme_probability: 0.4,
  })
  const [reasoningResult, setReasoningResult] = useState(null)
  const [reasoningLoading, setReasoningLoading] = useState(false)
  const [reasoningError, setReasoningError] = useState('')
  const [satelliteSafetyInput, setSatelliteSafetyInput] = useState({
    flare_intensity: 0.5,
    radiation_risk: 0.6,
    geomagnetic_probability: 0.4,
  })
  const [satelliteSafetyResult, setSatelliteSafetyResult] = useState(null)
  const [satelliteSafetyLoading, setSatelliteSafetyLoading] = useState(false)
  const [satelliteSafetyError, setSatelliteSafetyError] = useState('')

  useEffect(() => {
    const controller = new AbortController()

    const loadData = async () => {
      try {
        setLoading(true)
        setError('')

        const [solarResponse, geomagneticResponse, analysisResponse] = await Promise.all([
          fetch(`${apiBase}/solar-flares`, { signal: controller.signal }),
          fetch(`${apiBase}/geomagnetic-storms`, { signal: controller.signal }),
          fetch(`${apiBase}/space-analysis`, { signal: controller.signal }),
        ])

        if (!solarResponse.ok || !geomagneticResponse.ok || !analysisResponse.ok) {
          throw new Error('One or more API requests failed')
        }

        const [solarData, geomagneticData, analysisData] = await Promise.all([
          solarResponse.json(),
          geomagneticResponse.json(),
          analysisResponse.json(),
        ])

        setSolarFlares(Array.isArray(solarData) ? solarData : [])
        setGeomagneticStorms(Array.isArray(geomagneticData) ? geomagneticData : [])
        setAnalysis(analysisData)
      } catch (fetchError) {
        if (fetchError.name !== 'AbortError') {
          setError(fetchError.message || 'Failed to load space weather data')
        }
      } finally {
        setLoading(false)
      }
    }

    loadData()

    return () => controller.abort()
  }, [apiBase])

  const latestStorm = geomagneticStorms[geomagneticStorms.length - 1]
  const latestFlare = solarFlares[0]
  const risk = analysis?.risk_level

  const classTypeToPredictionValues = (classType) => {
    const match = /^([ABCMX])(\d+(?:\.\d+)?)$/i.exec(classType || '')
    if (!match) {
      return {
        xray_flux: 0.000001,
        flare_intensity: 1,
      }
    }

    const letter = match[1].toUpperCase()
    const intensity = Number(match[2])
    const scale = {
      A: 1e-8,
      B: 1e-7,
      C: 1e-6,
      M: 1e-5,
      X: 1e-4,
    }[letter]

    return {
      xray_flux: intensity * scale,
      flare_intensity: intensity,
    }
  }

  const handlePredictionInputChange = (event) => {
    const { name, value } = event.target
    setPredictionInput((current) => ({
      ...current,
      [name]: value,
    }))
  }

  const submitPrediction = async (event) => {
    event.preventDefault()

    setPredictionLoading(true)
    setPredictionError('')

    try {
      const response = await fetch(`${apiBase}/prediction/dangerous-flare`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          xray_flux: Number(predictionInput.xray_flux),
          sunspot_count: Number(predictionInput.sunspot_count),
          flare_intensity: Number(predictionInput.flare_intensity),
        }),
      })

      if (!response.ok) {
        throw new Error('Prediction request failed')
      }

      const result = await response.json()
      setPredictionResult(result)
    } catch (predictionRequestError) {
      setPredictionError(predictionRequestError.message || 'Unable to fetch prediction')
      setPredictionResult(null)
    } finally {
      setPredictionLoading(false)
    }
  }

  const useLatestObservedValues = () => {
    const { xray_flux, flare_intensity } = classTypeToPredictionValues(latestFlare?.classType)
    const kpIndex = Number(latestStorm?.kp_index)
    const derivedSunspotCount = Number.isFinite(kpIndex) ? Math.max(0, Math.round(50 + kpIndex * 20)) : 100

    setPredictionInput({
      xray_flux: String(xray_flux),
      flare_intensity: String(flare_intensity),
      sunspot_count: String(derivedSunspotCount),
    })
  }

  const handleTrainingFileChange = (event) => {
    setTrainingFile(event.target.files?.[0] || null)
  }

  const submitTrainingCSV = async (event) => {
    event.preventDefault()

    if (!trainingFile) {
      setTrainingError('Please select a CSV file')
      return
    }

    setTrainingLoading(true)
    setTrainingError('')
    setTrainingResult(null)

    try {
      const formData = new FormData()
      formData.append('file', trainingFile)

      const response = await fetch(`${apiBase}/train/csv`, {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || 'Training request failed')
      }

      const result = await response.json()
      setTrainingResult(result)
      setTrainingFile(null)
      if (event.target) {
        event.target.reset()
      }
    } catch (trainingRequestError) {
      setTrainingError(trainingRequestError.message || 'Unable to train model')
      setTrainingResult(null)
    } finally {
      setTrainingLoading(false)
    }
  }

  const handleWorkflowInputChange = (event) => {
    const { name, value } = event.target
    setWorkflowInput((current) => ({
      ...current,
      [name]: name === 'cme_direction' ? value : isNaN(Number(value)) ? value : Number(value),
    }))
  }

  const submitWorkflowAnalysis = async (event) => {
    event.preventDefault()

    setWorkflowLoading(true)
    setWorkflowError('')

    try {
      const response = await fetch(`${apiBase}/workflow/space-weather`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(workflowInput),
      })

      if (!response.ok) {
        throw new Error('Workflow request failed')
      }

      const result = await response.json()
      setWorkflowResult(result)
    } catch (workflowRequestError) {
      setWorkflowError(workflowRequestError.message || 'Unable to fetch workflow analysis')
      setWorkflowResult(null)
    } finally {
      setWorkflowLoading(false)
    }
  }

  const handleReasoningInputChange = (event) => {
    const { name, value } = event.target
    setReasoningInput((current) => ({
      ...current,
      [name]: Number(value),
    }))
  }

  const submitReasoningAnalysis = async (event) => {
    event.preventDefault()

    setReasoningLoading(true)
    setReasoningError('')

    try {
      const response = await fetch(`${apiBase}/reasoning/analyze`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(reasoningInput),
      })

      if (!response.ok) {
        throw new Error('Reasoning analysis failed')
      }

      const result = await response.json()
      setReasoningResult(result)
    } catch (reasoningRequestError) {
      setReasoningError(reasoningRequestError.message || 'Unable to fetch reasoning analysis')
      setReasoningResult(null)
    } finally {
      setReasoningLoading(false)
    }
  }

  const handleSatelliteSafetyInputChange = (event) => {
    const { name, value } = event.target
    setSatelliteSafetyInput((current) => ({
      ...current,
      [name]: Number(value),
    }))
  }

  const submitSatelliteSafetyAnalysis = async (event) => {
    event.preventDefault()

    setSatelliteSafetyLoading(true)
    setSatelliteSafetyError('')

    try {
      const response = await fetch(`${apiBase}/satellite-safety/analyze`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(satelliteSafetyInput),
      })

      if (!response.ok) {
        throw new Error('Satellite safety analysis failed')
      }

      const result = await response.json()
      setSatelliteSafetyResult(result)
    } catch (safetyRequestError) {
      setSatelliteSafetyError(safetyRequestError.message || 'Unable to fetch satellite safety analysis')
      setSatelliteSafetyResult(null)
    } finally {
      setSatelliteSafetyLoading(false)
    }
  }

  return (
    <div className="relative min-h-screen overflow-x-hidden text-slate-100">
      <div className="fixed inset-0 z-0">
        <Galaxy
          mouseRepulsion
          mouseInteraction
          density={1}
          glowIntensity={0.3}
          saturation={0}
          hueShift={140}
          twinkleIntensity={0.3}
          rotationSpeed={0.1}
          repulsionStrength={10}
          autoCenterRepulsion={0}
          starSpeed={0.5}
          speed={1}
          transparent={false}
        />
      </div>
      <div className="relative z-10 mx-auto flex min-h-screen max-w-6xl flex-col px-6 py-10 lg:px-10">
        <header className="mb-8 rounded-3xl border border-white/10 bg-black/70 p-8 shadow-2xl shadow-black/30 backdrop-blur">
          <p className="text-sm uppercase tracking-[0.35em] text-cyan-300/80">AI Space Weather Monitoring</p>
          <h1 className="mt-3 text-4xl font-semibold tracking-tight sm:text-5xl">Live solar and geomagnetic conditions</h1>
          <p className="mt-4 max-w-3xl text-slate-300">
            This dashboard streams data from the FastAPI backend and summarizes recent solar flares,
            geomagnetic activity, and the current risk analysis.
          </p>
          <div className="mt-6 flex flex-wrap gap-3 text-sm text-slate-300">
            <span className="rounded-full border border-white/15 bg-white/5 px-4 py-2">API: {apiBase}</span>
            <span className="rounded-full border border-white/15 bg-white/5 px-4 py-2">
              Status: {loading ? 'Loading' : error ? 'Needs attention' : 'Connected'}
            </span>
          </div>
        </header>

        {error ? (
          <div className="mb-8 rounded-2xl border border-rose-400/20 bg-rose-500/10 p-4 text-rose-100">
            {error}
          </div>
        ) : null}

        <main className="grid gap-6 lg:grid-cols-3">
          <section className="rounded-3xl border border-white/10 bg-white/5 p-6 backdrop-blur">
            <h2 className="text-lg font-semibold text-cyan-200">Risk Summary</h2>
            <div className="mt-4 space-y-3 text-sm text-slate-300">
              <p>
                <span className="text-slate-400">Latest Kp:</span> {analysis?.kp_index ?? 'N/A'}
              </p>
              <p>
                <span className="text-slate-400">Risk level:</span> {risk?.risk_level ?? 'N/A'}
              </p>
              <p>
                <span className="text-slate-400">Description:</span> {risk?.description ?? 'No analysis yet'}
              </p>
              <p>
                <span className="text-slate-400">Recommendation:</span> {risk?.recommendation ?? 'No recommendation available'}
              </p>
            </div>
          </section>

          <section className="rounded-3xl border border-white/10 bg-white/5 p-6 backdrop-blur">
            <h2 className="text-lg font-semibold text-cyan-200">Latest Geomagnetic Reading</h2>
            <div className="mt-4 space-y-3 text-sm text-slate-300">
              <p>
                <span className="text-slate-400">Time tag:</span> {latestStorm?.time_tag ?? 'N/A'}
              </p>
              <p>
                <span className="text-slate-400">Kp index:</span> {latestStorm?.kp_index ?? 'N/A'}
              </p>
              <p>
                <span className="text-slate-400">Estimated Kp:</span> {latestStorm?.estimated_kp ?? 'N/A'}
              </p>
              <p>
                <span className="text-slate-400">Code:</span> {latestStorm?.kp ?? 'N/A'}
              </p>
            </div>
          </section>

          <section className="rounded-3xl border border-white/10 bg-white/5 p-6 backdrop-blur">
            <h2 className="text-lg font-semibold text-cyan-200">Latest Solar Flare</h2>
            <div className="mt-4 space-y-3 text-sm text-slate-300">
              <p>
                <span className="text-slate-400">Begin:</span> {latestFlare?.beginTime ?? 'N/A'}
              </p>
              <p>
                <span className="text-slate-400">Peak:</span> {latestFlare?.peakTime ?? 'N/A'}
              </p>
              <p>
                <span className="text-slate-400">Class:</span> {latestFlare?.classType ?? 'N/A'}
              </p>
              <p>
                <span className="text-slate-400">Region:</span> {latestFlare?.sourceLocation ?? 'N/A'}
              </p>
            </div>
          </section>
        </main>

        <section className="mt-6 grid gap-6 lg:grid-cols-2">
          <div className="rounded-3xl border border-white/10 bg-slate-900/70 p-6">
            <div className="flex items-center justify-between gap-4">
              <h2 className="text-lg font-semibold text-cyan-200">Backend Snapshot</h2>
              <span className="text-sm text-slate-400">{loading ? 'Refreshing...' : 'Live'}</span>
            </div>
            <div className="mt-4 max-h-80 overflow-auto rounded-2xl border border-white/10 bg-black/20 p-4 text-xs text-slate-300">
              <pre className="whitespace-pre-wrap break-words">{JSON.stringify({ analysis, latestStorm, latestFlare }, null, 2)}</pre>
            </div>
          </div>

          <div className="rounded-3xl border border-white/10 bg-slate-900/70 p-6">
            <h2 className="text-lg font-semibold text-cyan-200">Counts</h2>
            <div className="mt-4 grid grid-cols-3 gap-4 text-center text-sm text-slate-300">
              <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
                <div className="text-3xl font-semibold text-white">{loading ? '...' : solarFlares.length}</div>
                <div className="mt-1">Solar flares</div>
              </div>
              <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
                <div className="text-3xl font-semibold text-white">{loading ? '...' : geomagneticStorms.length}</div>
                <div className="mt-1">Geomagnetic points</div>
              </div>
              <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
                <div className="text-3xl font-semibold text-white">{loading ? '...' : (risk?.risk_level ?? 'N/A')}</div>
                <div className="mt-1">Risk tier</div>
              </div>
            </div>
          </div>
        </section>

        <section className="mt-6 rounded-3xl border border-white/10 bg-slate-900/70 p-6">
          <h2 className="text-lg font-semibold text-cyan-200">Dangerous Flare Predictor</h2>
          <p className="mt-2 text-sm text-slate-300">
            Enter flare features to predict the probability of a dangerous event.
          </p>

          <form className="mt-5 grid gap-4 lg:grid-cols-3" onSubmit={submitPrediction}>
            <label className="flex flex-col gap-2 text-sm text-slate-300">
              X-ray flux
              <input
                className="rounded-xl border border-white/10 bg-black/30 px-3 py-2 text-slate-100 outline-none ring-cyan-400/50 focus:ring"
                name="xray_flux"
                step="any"
                min="0"
                type="number"
                value={predictionInput.xray_flux}
                onChange={handlePredictionInputChange}
                required
              />
            </label>

            <label className="flex flex-col gap-2 text-sm text-slate-300">
              Sunspot count
              <input
                className="rounded-xl border border-white/10 bg-black/30 px-3 py-2 text-slate-100 outline-none ring-cyan-400/50 focus:ring"
                name="sunspot_count"
                min="0"
                type="number"
                value={predictionInput.sunspot_count}
                onChange={handlePredictionInputChange}
                required
              />
            </label>

            <label className="flex flex-col gap-2 text-sm text-slate-300">
              Flare intensity
              <input
                className="rounded-xl border border-white/10 bg-black/30 px-3 py-2 text-slate-100 outline-none ring-cyan-400/50 focus:ring"
                name="flare_intensity"
                step="0.1"
                min="0"
                type="number"
                value={predictionInput.flare_intensity}
                onChange={handlePredictionInputChange}
                required
              />
            </label>

            <div className="lg:col-span-3 flex flex-wrap gap-3">
              <button
                type="button"
                onClick={useLatestObservedValues}
                className="rounded-xl border border-white/20 bg-white/5 px-5 py-2.5 text-sm font-medium text-slate-100 transition hover:bg-white/10"
              >
                Use Latest Observed Values
              </button>

              <button
                type="submit"
                disabled={predictionLoading}
                className="rounded-xl border border-cyan-400/30 bg-cyan-500/20 px-5 py-2.5 text-sm font-medium text-cyan-100 transition hover:bg-cyan-500/30 disabled:cursor-not-allowed disabled:opacity-60"
              >
                {predictionLoading ? 'Predicting...' : 'Predict Dangerous Flare'}
              </button>
            </div>
          </form>

          <p className="mt-3 text-xs text-slate-400">
            Autofill maps the latest flare class to X-ray flux and intensity, and derives a sunspot count from current Kp.
          </p>

          {predictionError ? (
            <div className="mt-4 rounded-2xl border border-rose-400/20 bg-rose-500/10 p-3 text-sm text-rose-100">
              {predictionError}
            </div>
          ) : null}

          {predictionResult ? (
            <div className="mt-4 grid gap-4 rounded-2xl border border-white/10 bg-black/20 p-4 text-sm text-slate-200 sm:grid-cols-2">
              <p>
                <span className="text-slate-400">Probability:</span>{' '}
                {(predictionResult.probability * 100).toFixed(2)}%
              </p>
              <p>
                <span className="text-slate-400">Risk category:</span> {predictionResult.risk_category}
              </p>
            </div>
          ) : null}
        </section>

        <section className="mt-6 rounded-3xl border border-white/10 bg-slate-900/70 p-6">
          <h2 className="text-lg font-semibold text-cyan-200">Train Model from CSV</h2>
          <p className="mt-2 text-sm text-slate-300">
            Upload a CSV file with columns: xray_flux, sunspot_count, flare_intensity, dangerous_flare to train the model.
          </p>

          <form className="mt-5 flex flex-col gap-4 sm:flex-row sm:items-end sm:gap-3" onSubmit={submitTrainingCSV}>
            <label className="flex flex-1 flex-col gap-2 text-sm text-slate-300">
              CSV File
              <input
                className="rounded-xl border border-white/10 bg-black/30 px-3 py-2 text-slate-100 file:mr-3 file:rounded file:border-0 file:bg-cyan-500/20 file:px-3 file:py-1 file:text-sm file:text-cyan-100 outline-none ring-cyan-400/50 focus:ring"
                type="file"
                accept=".csv"
                onChange={handleTrainingFileChange}
                required
              />
            </label>

            <button
              type="submit"
              disabled={trainingLoading || !trainingFile}
              className="rounded-xl border border-cyan-400/30 bg-cyan-500/20 px-5 py-2.5 text-sm font-medium text-cyan-100 transition hover:bg-cyan-500/30 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {trainingLoading ? 'Training...' : 'Train Model'}
            </button>
          </form>

          <p className="mt-3 text-xs text-slate-400">
            The model will be trained on the provided data and saved to the backend.
          </p>

          {trainingError ? (
            <div className="mt-4 rounded-2xl border border-rose-400/20 bg-rose-500/10 p-3 text-sm text-rose-100">
              {trainingError}
            </div>
          ) : null}

          {trainingResult ? (
            <div className="mt-4 grid gap-4 rounded-2xl border border-white/10 bg-black/20 p-4 text-sm text-slate-200">
              <div className="grid grid-cols-2 gap-4">
                <p>
                  <span className="text-slate-400">Accuracy:</span> {(trainingResult.accuracy * 100).toFixed(2)}%
                </p>
                <p>
                  <span className="text-slate-400">Train rows:</span> {trainingResult.train_rows}
                </p>
                <p>
                  <span className="text-slate-400">Test rows:</span> {trainingResult.test_rows}
                </p>
                <p>
                  <span className="text-slate-400">Model path:</span> {trainingResult.model_path}
                </p>
              </div>
              <p>
                <span className="text-slate-400">Features:</span> {trainingResult.features?.join(', ')}
              </p>
              <p className="text-cyan-300">{trainingResult.message}</p>
            </div>
          ) : null}
        </section>

        <section className="mt-6 rounded-3xl border border-white/10 bg-slate-900/70 p-6">
          <h2 className="text-lg font-semibold text-cyan-200">Multi-Agent Space Weather Intelligence</h2>
          <p className="mt-2 text-sm text-slate-300">
            Coordinated analysis using Solar, CME, Risk, and Alert agents for comprehensive space weather assessment.
          </p>

          <form className="mt-5 grid gap-4 lg:grid-cols-3" onSubmit={submitWorkflowAnalysis}>
            <label className="flex flex-col gap-2 text-sm text-slate-300">
              Flare Class
              <input
                className="rounded-xl border border-white/10 bg-black/30 px-3 py-2 text-slate-100 outline-none ring-cyan-400/50 focus:ring"
                name="solar_flare_class"
                type="text"
                placeholder="M5.6"
                value={workflowInput.solar_flare_class}
                onChange={handleWorkflowInputChange}
                required
              />
            </label>

            <label className="flex flex-col gap-2 text-sm text-slate-300">
              X-ray Flux
              <input
                className="rounded-xl border border-white/10 bg-black/30 px-3 py-2 text-slate-100 outline-none ring-cyan-400/50 focus:ring"
                name="xray_flux"
                step="any"
                min="0"
                type="number"
                value={workflowInput.xray_flux}
                onChange={handleWorkflowInputChange}
                required
              />
            </label>

            <label className="flex flex-col gap-2 text-sm text-slate-300">
              Sunspot Count
              <input
                className="rounded-xl border border-white/10 bg-black/30 px-3 py-2 text-slate-100 outline-none ring-cyan-400/50 focus:ring"
                name="sunspot_count"
                min="0"
                type="number"
                value={workflowInput.sunspot_count}
                onChange={handleWorkflowInputChange}
                required
              />
            </label>

            <label className="flex flex-col gap-2 text-sm text-slate-300">
              CME Speed (km/s)
              <input
                className="rounded-xl border border-white/10 bg-black/30 px-3 py-2 text-slate-100 outline-none ring-cyan-400/50 focus:ring"
                name="cme_speed"
                min="0"
                type="number"
                value={workflowInput.cme_speed}
                onChange={handleWorkflowInputChange}
                required
              />
            </label>

            <label className="flex flex-col gap-2 text-sm text-slate-300">
              CME Direction
              <select
                className="rounded-xl border border-white/10 bg-black/30 px-3 py-2 text-slate-100 outline-none ring-cyan-400/50 focus:ring"
                name="cme_direction"
                value={workflowInput.cme_direction}
                onChange={handleWorkflowInputChange}
              >
                <option value="yes">Earth-directed</option>
                <option value="no">Not Earth-directed</option>
              </select>
            </label>

            <button
              type="submit"
              disabled={workflowLoading}
              className="h-fit rounded-xl border border-cyan-400/30 bg-cyan-500/20 px-5 py-2.5 text-sm font-medium text-cyan-100 transition hover:bg-cyan-500/30 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {workflowLoading ? 'Analyzing...' : 'Analyze'}
            </button>
          </form>

          {workflowError ? (
            <div className="mt-4 rounded-2xl border border-rose-400/20 bg-rose-500/10 p-3 text-sm text-rose-100">
              {workflowError}
            </div>
          ) : null}

          {workflowResult ? (
            <div className="mt-6 space-y-4 rounded-2xl border border-white/10 bg-black/20 p-4">
              <div className="mb-4 flex items-center justify-between rounded-xl bg-white/5 p-3">
                <h3 className="font-semibold text-cyan-200">Risk Assessment: {workflowResult.final_risk_level}</h3>
                <span className="text-lg font-bold text-cyan-300">{(workflowResult.final_probability * 100).toFixed(1)}%</span>
              </div>

              <p className="text-sm text-slate-200">{workflowResult.executive_summary}</p>

              <div className="grid gap-4 sm:grid-cols-2">
                <div className="rounded-lg border border-white/5 bg-white/5 p-3">
                  <h4 className="text-sm font-medium text-cyan-300">Solar Analysis</h4>
                  <div className="mt-2 space-y-1 text-xs text-slate-300">
                    <p>Severity: {(workflowResult.solar_analysis.flare_severity * 100).toFixed(0)}%</p>
                    <p>Probability: {(workflowResult.solar_analysis.probability_score * 100).toFixed(1)}%</p>
                    <p className="text-slate-400">{workflowResult.solar_analysis.explanation}</p>
                  </div>
                </div>

                <div className="rounded-lg border border-white/5 bg-white/5 p-3">
                  <h4 className="text-sm font-medium text-cyan-300">CME Analysis</h4>
                  <div className="mt-2 space-y-1 text-xs text-slate-300">
                    <p>Danger: {(workflowResult.cme_analysis.cme_danger * 100).toFixed(0)}%</p>
                    <p>Direction: {workflowResult.cme_analysis.direction}</p>
                    <p>Speed: {workflowResult.cme_analysis.speed_km_s} km/s</p>
                  </div>
                </div>

                <div className="rounded-lg border border-white/5 bg-white/5 p-3">
                  <h4 className="text-sm font-medium text-cyan-300">Risk Analysis</h4>
                  <div className="mt-2 space-y-1 text-xs text-slate-300">
                    <p>Satellite: {(workflowResult.risk_analysis.satellite_risk * 100).toFixed(0)}%</p>
                    <p>Infrastructure: {(workflowResult.risk_analysis.infrastructure_risk * 100).toFixed(0)}%</p>
                    <p>Systems: {workflowResult.risk_analysis.affected_systems.slice(0, 2).join(', ')}</p>
                  </div>
                </div>

                <div className="rounded-lg border border-white/5 bg-white/5 p-3">
                  <h4 className="text-sm font-medium text-cyan-300">Alert Details</h4>
                  <div className="mt-2 space-y-1 text-xs text-slate-300">
                    <p>Level: {workflowResult.alert_message.alert_level}</p>
                    <p className="text-slate-400">{workflowResult.alert_message.message}</p>
                  </div>
                </div>
              </div>

              {workflowResult.alert_message.recommendations?.length > 0 && (
                <div className="rounded-lg border border-white/5 bg-white/5 p-3">
                  <h4 className="text-sm font-medium text-cyan-300">Recommendations</h4>
                  <ul className="mt-2 list-inside space-y-1 text-xs text-slate-300">
                    {workflowResult.alert_message.recommendations.map((rec, idx) => (
                      <li key={idx}>• {rec}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          ) : null}
        </section>

        <section className="mt-6 rounded-3xl border border-white/10 bg-slate-900/70 p-6">
          <h2 className="text-lg font-semibold text-cyan-200">AI Reasoning System - Detailed Event Analysis</h2>
          <p className="mt-2 text-sm text-slate-300">
            Generate comprehensive AI reasoning for space weather events with detailed danger assessment, satellite impact, communication risks, and recommendations.
          </p>

          <form className="mt-5 grid gap-4 lg:grid-cols-3" onSubmit={submitReasoningAnalysis}>
            <label className="flex flex-col gap-2 text-sm text-slate-300">
              Flare Intensity (0-1)
              <input
                className="rounded-xl border border-white/10 bg-black/30 px-3 py-2 text-slate-100 outline-none ring-cyan-400/50 focus:ring"
                name="flare_intensity"
                type="number"
                step="0.1"
                min="0"
                max="1"
                value={reasoningInput.flare_intensity}
                onChange={handleReasoningInputChange}
                required
              />
            </label>

            <label className="flex flex-col gap-2 text-sm text-slate-300">
              Geomagnetic Risk (0-1)
              <input
                className="rounded-xl border border-white/10 bg-black/30 px-3 py-2 text-slate-100 outline-none ring-cyan-400/50 focus:ring"
                name="geomagnetic_risk"
                type="number"
                step="0.1"
                min="0"
                max="1"
                value={reasoningInput.geomagnetic_risk}
                onChange={handleReasoningInputChange}
                required
              />
            </label>

            <label className="flex flex-col gap-2 text-sm text-slate-300">
              CME Probability (0-1)
              <input
                className="rounded-xl border border-white/10 bg-black/30 px-3 py-2 text-slate-100 outline-none ring-cyan-400/50 focus:ring"
                name="cme_probability"
                type="number"
                step="0.1"
                min="0"
                max="1"
                value={reasoningInput.cme_probability}
                onChange={handleReasoningInputChange}
                required
              />
            </label>

            <button
              type="submit"
              disabled={reasoningLoading}
              className="h-fit rounded-xl border border-cyan-400/30 bg-cyan-500/20 px-5 py-2.5 text-sm font-medium text-cyan-100 transition hover:bg-cyan-500/30 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {reasoningLoading ? 'Analyzing...' : 'Generate Reasoning'}
            </button>
          </form>

          {reasoningError ? (
            <div className="mt-4 rounded-2xl border border-rose-400/20 bg-rose-500/10 p-3 text-sm text-rose-100">
              {reasoningError}
            </div>
          ) : null}

          {reasoningResult ? (
            <div className="mt-6 space-y-4">
              <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                <h3 className="mb-3 text-lg font-semibold text-cyan-200">Danger Assessment</h3>
                <div className="space-y-2 text-sm">
                  <p>
                    <span className="text-slate-400">Risk Level:</span> <span className="font-semibold text-cyan-300">{reasoningResult.danger_assessment.danger_level}</span>
                  </p>
                  <p>
                    <span className="text-slate-400">Combined Score:</span> {(reasoningResult.danger_assessment.combined_danger_score * 100).toFixed(1)}%
                  </p>
                  <div className="mt-3">
                    <p className="text-slate-400 mb-2">Why This Event Is Dangerous:</p>
                    <ul className="space-y-1 list-inside text-slate-300">
                      {reasoningResult.danger_assessment.danger_reasons.map((reason, idx) => (
                        <li key={idx}>• {reason}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>

              <div className="grid gap-4 md:grid-cols-2">
                <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                  <h3 className="mb-3 font-semibold text-cyan-200">Satellite Impact</h3>
                  <div className="space-y-2 text-xs text-slate-300">
                    <p>
                      <span className="text-slate-400">Risk:</span> {(reasoningResult.satellite_impact.satellite_risk_score * 100).toFixed(0)}%
                    </p>
                    <p>
                      <span className="text-slate-400">Satellites at Risk:</span> ~{reasoningResult.satellite_impact.total_satellites_at_risk.toLocaleString()}
                    </p>
                    <div className="mt-2">
                      <p className="text-slate-400 mb-1">Impact Mechanisms:</p>
                      <ul className="list-inside space-y-1">
                        {reasoningResult.satellite_impact.impact_mechanisms.slice(0, 2).map((mech, idx) => (
                          <li key={idx} className="text-slate-300">• {mech}</li>
                        ))}
                      </ul>
                    </div>
                  </div>
                </div>

                <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                  <h3 className="mb-3 font-semibold text-cyan-200">Communication Risk</h3>
                  <div className="space-y-2 text-xs text-slate-300">
                    <p>
                      <span className="text-slate-400">Risk:</span> {(reasoningResult.communication_risk.communication_risk_score * 100).toFixed(0)}%
                    </p>
                    <p>
                      <span className="text-slate-400">Outage Probability:</span> {(reasoningResult.communication_risk.outage_probability * 100).toFixed(0)}%
                    </p>
                    <p>
                      <span className="text-slate-400">Est. Outage Duration:</span> {reasoningResult.communication_risk.estimated_outage_duration_hours.toFixed(1)} hours
                    </p>
                    <p className="text-slate-400 mt-2 mb-1">Affected Systems:</p>
                    <ul className="list-inside space-y-1">
                      {reasoningResult.communication_risk.affected_communication_systems.slice(0, 2).map((sys, idx) => (
                        <li key={idx} className="text-slate-300">• {sys}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>

              <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                <h3 className="mb-3 font-semibold text-cyan-200">Recommended Actions</h3>
                <div className="space-y-3">
                  <div>
                    <p className="text-sm text-slate-400 mb-2">Immediate Actions:</p>
                    <ul className="space-y-1 text-sm list-inside text-slate-300">
                      {reasoningResult.recommended_actions.immediate_actions.slice(0, 3).map((action, idx) => (
                        <li key={idx}>• {action}</li>
                      ))}
                    </ul>
                  </div>
                  {reasoningResult.recommended_actions.contingency_plans.length > 0 && (
                    <div>
                      <p className="text-sm text-slate-400 mb-2">Contingency Plans:</p>
                      <ul className="space-y-1 text-sm list-inside text-slate-300">
                        {reasoningResult.recommended_actions.contingency_plans.slice(0, 2).map((plan, idx) => (
                          <li key={idx}>• {plan}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              </div>
            </div>
          ) : null}
        </section>

        <section className="rounded-3xl border border-white/10 bg-white/5 p-6 backdrop-blur lg:col-span-3">
          <h2 className="text-lg font-semibold text-cyan-200">Autonomous Satellite Safety Decision Engine</h2>
          <p className="mt-2 text-sm text-slate-300">
            Real-time decisions for satellite protection: activity reduction, communication rerouting, backup activation, and safe operating windows.
          </p>
          <form className="mt-5 grid gap-4 lg:grid-cols-3" onSubmit={submitSatelliteSafetyAnalysis}>
            <div className="flex flex-col">
              <label className="mb-2 text-sm font-medium text-slate-300">Flare Intensity (0-1)</label>
              <input
                type="number"
                name="flare_intensity"
                min="0"
                max="1"
                step="0.01"
                value={satelliteSafetyInput.flare_intensity}
                onChange={handleSatelliteSafetyInputChange}
                className="rounded-xl border border-cyan-400/30 bg-cyan-400/5 px-4 py-2 text-slate-100 focus:border-cyan-300 focus:outline-none focus:ring-2 focus:ring-cyan-300/10"
              />
            </div>
            <div className="flex flex-col">
              <label className="mb-2 text-sm font-medium text-slate-300">Radiation Risk (0-1)</label>
              <input
                type="number"
                name="radiation_risk"
                min="0"
                max="1"
                step="0.01"
                value={satelliteSafetyInput.radiation_risk}
                onChange={handleSatelliteSafetyInputChange}
                className="rounded-xl border border-cyan-400/30 bg-cyan-400/5 px-4 py-2 text-slate-100 focus:border-cyan-300 focus:outline-none focus:ring-2 focus:ring-cyan-300/10"
              />
            </div>
            <div className="flex flex-col">
              <label className="mb-2 text-sm font-medium text-slate-300">Geomagnetic Storm Probability (0-1)</label>
              <input
                type="number"
                name="geomagnetic_probability"
                min="0"
                max="1"
                step="0.01"
                value={satelliteSafetyInput.geomagnetic_probability}
                onChange={handleSatelliteSafetyInputChange}
                className="rounded-xl border border-cyan-400/30 bg-cyan-400/5 px-4 py-2 text-slate-100 focus:border-cyan-300 focus:outline-none focus:ring-2 focus:ring-cyan-300/10"
              />
            </div>
            <div className="flex items-end">
              <button
                type="submit"
                disabled={satelliteSafetyLoading}
                className="w-full rounded-xl bg-cyan-500 px-6 py-2 font-medium text-slate-950 hover:bg-cyan-400 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {satelliteSafetyLoading ? 'Analyzing...' : 'Generate Decisions'}
              </button>
            </div>
          </form>

          {satelliteSafetyError ? (
            <div className="mt-4 rounded-xl border border-rose-400/20 bg-rose-500/10 p-3 text-sm text-rose-100">
              {satelliteSafetyError}
            </div>
          ) : null}

          {satelliteSafetyResult ? (
            <div className="mt-6 space-y-4">
              <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                <div className="flex items-center justify-between mb-3">
                  <h3 className="font-semibold text-cyan-200">Overall Threat Assessment</h3>
                  <span className={`px-3 py-1 rounded-full text-sm font-medium ${
                    satelliteSafetyResult.emergency_level === 'NORMAL' ? 'bg-green-500/20 text-green-200' :
                    satelliteSafetyResult.emergency_level === 'CAUTION' ? 'bg-yellow-500/20 text-yellow-200' :
                    satelliteSafetyResult.emergency_level === 'WARNING' ? 'bg-orange-500/20 text-orange-200' :
                    satelliteSafetyResult.emergency_level === 'ALERT' ? 'bg-red-500/20 text-red-200' :
                    'bg-purple-500/20 text-purple-200'
                  }`}>
                    {satelliteSafetyResult.emergency_level}
                  </span>
                </div>
                <div className="space-y-2">
                  <p className="text-sm"><span className="text-slate-400">Threat Level:</span> <span className="text-slate-200">{(satelliteSafetyResult.overall_threat_level * 100).toFixed(1)}%</span></p>
                  <div>
                    <p className="text-sm text-slate-400 mb-2">Summary:</p>
                    <ul className="space-y-1 text-sm list-inside text-slate-300">
                      {satelliteSafetyResult.summary.slice(0, 3).map((item, idx) => (
                        <li key={idx}>• {item}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>

              <div className="grid gap-4 lg:grid-cols-2">
                <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                  <h3 className="mb-3 font-semibold text-cyan-200">Activity Reduction</h3>
                  <div className="space-y-2 text-sm">
                    <p><span className="text-slate-400">Level:</span> <span className="text-slate-200">{satelliteSafetyResult.activity_reduction.reduction_level}</span></p>
                    <p><span className="text-slate-400">Reduction:</span> <span className="text-slate-200">{satelliteSafetyResult.activity_reduction.reduction_percentage}%</span></p>
                    <p><span className="text-slate-400">Duration:</span> <span className="text-slate-200">{satelliteSafetyResult.activity_reduction.estimated_duration_hours} hours</span></p>
                    {satelliteSafetyResult.activity_reduction.reduction_strategies.length > 0 && (
                      <div>
                        <p className="text-slate-400 mb-1">Strategies:</p>
                        <ul className="space-y-1 list-inside text-slate-300">
                          {satelliteSafetyResult.activity_reduction.reduction_strategies.slice(0, 2).map((strat, idx) => (
                            <li key={idx} className="text-xs">• {strat}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                </div>

                <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                  <h3 className="mb-3 font-semibold text-cyan-200">Communication Rerouting</h3>
                  <div className="space-y-2 text-sm">
                    <p><span className="text-slate-400">Level:</span> <span className="text-slate-200">{satelliteSafetyResult.communication_rerouting.reroute_level}</span></p>
                    <p><span className="text-slate-400">Risk:</span> <span className="text-slate-200">{(satelliteSafetyResult.communication_rerouting.communication_risk * 100).toFixed(1)}%</span></p>
                    {satelliteSafetyResult.communication_rerouting.affected_frequency_bands.length > 0 && (
                      <div>
                        <p className="text-slate-400 mb-1">Affected Bands:</p>
                        <p className="text-xs text-slate-300">{satelliteSafetyResult.communication_rerouting.affected_frequency_bands.slice(0, 2).join(', ')}</p>
                      </div>
                    )}
                    {satelliteSafetyResult.communication_rerouting.priority_routes.length > 0 && (
                      <div>
                        <p className="text-slate-400 mb-1">Priority Routes:</p>
                        <p className="text-xs text-slate-300">{satelliteSafetyResult.communication_rerouting.priority_routes.slice(0, 2).join(', ')}</p>
                      </div>
                    )}
                  </div>
                </div>

                <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                  <h3 className="mb-3 font-semibold text-cyan-200">Backup System Activation</h3>
                  <div className="space-y-2 text-sm">
                    <p><span className="text-slate-400">Level:</span> <span className="text-slate-200">{satelliteSafetyResult.backup_system_activation.activation_level}</span></p>
                    <p><span className="text-slate-400">Activation Time:</span> <span className="text-slate-200">{satelliteSafetyResult.backup_system_activation.total_activation_time_sec}s</span></p>
                    {satelliteSafetyResult.backup_system_activation.systems_to_activate.length > 0 && (
                      <div>
                        <p className="text-slate-400 mb-1">Systems:</p>
                        <p className="text-xs text-slate-300">{satelliteSafetyResult.backup_system_activation.systems_to_activate.slice(0, 2).join(', ')}</p>
                      </div>
                    )}
                  </div>
                </div>

                <div className="rounded-2xl border border-white/10 bg-black/20 p-4">
                  <h3 className="mb-3 font-semibold text-cyan-200">Safe Operating Windows</h3>
                  <div className="space-y-2 text-sm">
                    <p><span className="text-slate-400">Threat Duration:</span> <span className="text-slate-200">{satelliteSafetyResult.safe_operating_windows.estimated_threat_duration_hours}h</span></p>
                    <p><span className="text-slate-400">Recovery Time:</span> <span className="text-slate-200">{satelliteSafetyResult.safe_operating_windows.estimated_recovery_time_hours}h</span></p>
                    <p><span className="text-slate-400">Total Impact:</span> <span className="text-slate-200">{satelliteSafetyResult.safe_operating_windows.total_impact_window_hours}h</span></p>
                    {satelliteSafetyResult.safe_operating_windows.safe_operating_windows.length > 0 && (
                      <div>
                        <p className="text-slate-400 mb-1">Windows:</p>
                        <p className="text-xs text-slate-300">{satelliteSafetyResult.safe_operating_windows.safe_operating_windows[0].window_name}</p>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            </div>
          ) : null}
        </section>
      </div>
    </div>
  )
}

export default App
