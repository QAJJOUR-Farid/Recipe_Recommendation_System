import { useState } from 'react'
import './index.css'

function App() {
  const [inputValue, setInputValue] = useState('')
  const [ingredients, setIngredients] = useState([])
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  const handleAddIngredient = (e) => {
    e.preventDefault()
    if (!inputValue.trim()) return
    
    const newIngredients = inputValue
      .split(',')
      .map(item => item.trim())
      .filter(item => item && !ingredients.includes(item.toLowerCase()))

    if (newIngredients.length > 0) {
      setIngredients([...ingredients, ...newIngredients.map(i => i.toLowerCase())])
    }
    setInputValue('')
  }

  const removeIngredient = (ingToRemove) => {
    setIngredients(ingredients.filter(ing => ing !== ingToRemove))
  }

  const fetchRecommendation = async () => {
    if (ingredients.length === 0) return
    
    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const response = await fetch('http://localhost:8000/api/recommend', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ ingredients }),
      })

      const data = await response.json()

      if (!response.ok) {
        // Use the error detail from FastAPI if available
        throw new Error(data.detail || "Le Chef IA rencontre une difficulté.")
      }

      setResult(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="container">
      <header className="header">
        <h1>Smart <span>Chef</span></h1>
        <p>Le système de recommandation culinaire intelligent</p>
      </header>

      <div className="input-section">
        <form onSubmit={handleAddIngredient} className="input-container">
          <input
            type="text"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            placeholder="Ex: oeuf, fromage, tomate..."
          />
          <button type="submit">Ajouter</button>
        </form>

        {ingredients.length > 0 && (
          <div style={{ marginBottom: '1.5rem' }}>
            <div className="chips-container">
              {ingredients.map((ing, idx) => (
                <div key={idx} className="chip">
                  {ing}
                  <button className="chip-remove" onClick={() => removeIngredient(ing)}>×</button>
                </div>
              ))}
            </div>
            
            <button 
              onClick={fetchRecommendation} 
              disabled={loading}
              style={{ marginTop: '1.5rem', width: '100%' }}
            >
              {loading ? 'Consultation en cours...' : 'Consulter le Chef IA'}
            </button>
          </div>
        )}
      </div>

      {loading && (
        <div className="loader-container">
          <div className="loader"></div>
        </div>
      )}

      {error && (
        <div className="result-card card-missing">
          <h3>Erreur</h3>
          <p>{error}</p>
        </div>
      )}

      {result && !loading && (
        <div className="results-section">
          <div className="result-card card-best">
            <h3>Meilleur Choix</h3>
            <p>{result.bestMatch}</p>
          </div>
          
          <div className="result-card card-missing">
            <h3>Lien Manquant</h3>
            <p>{result.missingLink}</p>
          </div>
          
          <div className="result-card card-tip">
            <h3>Astuce du Chef</h3>
            <p>{result.chefsTip}</p>
          </div>
        </div>
      )}
    </div>
  )
}

export default App
