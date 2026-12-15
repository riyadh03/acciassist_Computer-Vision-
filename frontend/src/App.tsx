import { useEffect, useState } from 'react'
import { getApiHealth } from './api/client'
import './App.css'

type ApiState =
  | { status: 'checking'; message: string }
  | { status: 'connected'; message: string }
  | { status: 'error'; message: string }

function App() {
  const [apiState, setApiState] = useState<ApiState>({
    status: 'checking',
    message: 'Vérification de l’API…',
  })

  useEffect(() => {
    let active = true

    getApiHealth()
      .then(() => {
        if (active) {
          setApiState({ status: 'connected', message: 'API disponible' })
        }
      })
      .catch((error: unknown) => {
        if (active) {
          setApiState({
            status: 'error',
            message:
              error instanceof Error ? error.message : 'Erreur inconnue de l’API',
          })
        }
      })

    return () => {
      active = false
    }
  }, [])

  return (
    <main className="app-shell">
      <header className="topbar">
        <a className="brand" href="/" aria-label="ACCIASSIST, accueil">
          <span className="brand-mark">A</span>
          <span>ACCIASSIST</span>
        </a>
        <span className="prototype-label">Prototype académique</span>
      </header>

      <section className="hero">
        <p className="eyebrow">Après un incident</p>
        <h1>Documentez la situation, étape par étape.</h1>
        <p className="intro">
          Préparez un dossier avec vos informations et des photos. Les futures
          analyses automatiques resteront des suggestions à vérifier.
        </p>
        <button className="primary-button" type="button" disabled>
          Créer un dossier <span aria-hidden="true">→</span>
        </button>
        <p className="coming-soon">
          Le parcours de création sera ajouté après la mise en place de l’API.
        </p>
      </section>

      <section className="status-card" aria-live="polite">
        <div>
          <p className="card-label">État du backend</p>
          <p className={`api-status api-status--${apiState.status}`}>
            <span className="status-dot" />
            {apiState.message}
          </p>
        </div>
        <code>GET /api/health</code>
      </section>

      <section className="steps" aria-label="Étapes prévues">
        <article className="step-card">
          <span className="step-number">01</span>
          <h2>Décrire</h2>
          <p>Les personnes, véhicules et informations déclarées.</p>
        </article>
        <article className="step-card">
          <span className="step-number">02</span>
          <h2>Ajouter des photos</h2>
          <p>Les originaux seront stockés séparément des résultats dérivés.</p>
        </article>
        <article className="step-card">
          <span className="step-number">03</span>
          <h2>Vérifier</h2>
          <p>Les prédictions du modèle devront être revues par une personne.</p>
        </article>
      </section>

      <footer className="footer">
        Les prédictions ne déterminent ni la responsabilité ni la couverture
        d’assurance.
      </footer>
    </main>
  )
}

export default App
