import { motion } from 'framer-motion'
import { useState } from 'react'
import './LandingPage.css'

const LandingPage = () => {
  const [selectedPillars, setSelectedPillars] = useState<string[]>([])

  const pillars = [
    {
      id: 'shelter',
      title: 'Shelter',
      icon: '🏠',
      description: 'Find a safe place to stay',
      color: '#A8D5E2',
      lightColor: '#E3F4F9'
    },
    {
      id: 'food',
      title: 'Food',
      icon: '🍎',
      description: 'Get help with meals and nutrition',
      color: '#FFB6B9',
      lightColor: '#FFE5E7'
    },
    {
      id: 'education',
      title: 'Education',
      icon: '📚',
      description: 'Access school support and resources',
      color: '#C7CEEA',
      lightColor: '#E8EBF7'
    },
    {
      id: 'not-sure',
      title: 'I\'m Not Sure',
      icon: '💭',
      description: 'Explore all options together',
      color: '#B8E6B8',
      lightColor: '#E8F5E8'
    }
  ]

  const togglePillar = (pillarId: string) => {
    setSelectedPillars(prev => {
      // If clicking on "not-sure"
      if (pillarId === 'not-sure') {
        if (prev.includes('not-sure')) {
          // Deselect "not-sure"
          return []
        } else {
          // Select only "not-sure", clear all others
          return ['not-sure']
        }
      }

      // If clicking on other pillars
      if (prev.includes(pillarId)) {
        // Deselect this pillar
        return prev.filter(id => id !== pillarId)
      } else {
        // If "not-sure" is currently selected, replace it with this pillar
        if (prev.includes('not-sure')) {
          return [pillarId]
        }
        // Otherwise just add this pillar to selection
        return [...prev, pillarId]
      }
    })
  }

  const isPillarDisabled = (pillarId: string) => {
    // "not-sure" is disabled if any other pillar is selected
    if (pillarId === 'not-sure' && selectedPillars.some(id => id !== 'not-sure')) {
      return true
    }
    // Other pillars are disabled if "not-sure" is selected
    if (pillarId !== 'not-sure' && selectedPillars.includes('not-sure')) {
      return true
    }
    return false
  }

  const handleContinue = () => {
    console.log('Selected pillars:', selectedPillars)
    // TODO: Navigate to intake flow with selected pillars
  }

  // Floating elements for background animation
  const floatingElements = [
    { emoji: '☁️', delay: 0, duration: 20 },
    { emoji: '☁️', delay: 3, duration: 25 },
    { emoji: '☁️', delay: 6, duration: 22 },
    { emoji: '⭐', delay: 1, duration: 18 },
    { emoji: '⭐', delay: 4, duration: 23 },
    { emoji: '✨', delay: 2, duration: 19 },
    { emoji: '✨', delay: 5, duration: 21 },
    { emoji: '🌙', delay: 7, duration: 26 },
  ]

  return (
    <div className="landing-page">
      {/* Animated Background */}
      <div className="animated-background">
        {floatingElements.map((element, index) => (
          <motion.div
            key={index}
            className="floating-element"
            initial={{
              x: Math.random() * window.innerWidth,
              y: -100,
              opacity: 0.3
            }}
            animate={{
              y: window.innerHeight + 100,
              x: Math.random() * window.innerWidth,
            }}
            transition={{
              duration: element.duration,
              delay: element.delay,
              repeat: Infinity,
              ease: "linear"
            }}
          >
            {element.emoji}
          </motion.div>
        ))}
      </div>

      {/* Main Content */}
      <div className="content-container">
        <motion.div
          className="header"
          initial={{ opacity: 0, y: -30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
        >
          <h1 className="title">Welcome 💙</h1>
          <p className="subtitle">
            You're not alone. We're here to help you find what you need.
          </p>
          <p className="description">
            Take your time, there's no rush. You can choose one or more areas where you need help:
          </p>
        </motion.div>

        <div className="pillars-container">
          {pillars.map((pillar, index) => {
            const isDisabled = isPillarDisabled(pillar.id)
            const isSelected = selectedPillars.includes(pillar.id)

            return (
              <motion.div
                key={pillar.id}
                className={`pillar-card ${isSelected ? 'selected' : ''} ${isDisabled ? 'disabled' : ''}`}
                initial={{ opacity: 0, y: 50 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.6, delay: index * 0.2 }}
                whileHover={!isDisabled ? {
                  scale: 1.05,
                  boxShadow: `0 20px 60px ${pillar.color}40`
                } : {}}
                whileTap={!isDisabled ? { scale: 0.98 } : {}}
                onClick={() => !isDisabled && togglePillar(pillar.id)}
                style={{
                  borderColor: isSelected ? pillar.color : 'transparent',
                  background: `linear-gradient(135deg, ${pillar.lightColor} 0%, white 100%)`,
                  cursor: isDisabled ? 'not-allowed' : 'pointer'
                }}
              >
                <motion.div
                  className="icon"
                  animate={{
                    rotate: isSelected ? 360 : 0,
                  }}
                  transition={{ duration: 0.5 }}
                >
                  {pillar.icon}
                </motion.div>
                <h2 className="pillar-title">{pillar.title}</h2>
                <p className="pillar-description">{pillar.description}</p>

                {isSelected && (
                  <motion.div
                    className="checkmark"
                    initial={{ scale: 0, opacity: 0 }}
                    animate={{ scale: 1, opacity: 1 }}
                    transition={{ duration: 0.3, type: "spring" }}
                  >
                    ✓
                  </motion.div>
                )}
              </motion.div>
            )
          })}
        </div>

        {selectedPillars.length > 0 && (
          <motion.div
            className="continue-section"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.4 }}
          >
            <motion.button
              className="main-continue-button"
              onClick={handleContinue}
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.98 }}
            >
              Continue with {selectedPillars.length} {selectedPillars.length === 1 ? 'area' : 'areas'} →
            </motion.button>
            <p className="selection-hint">You selected: {selectedPillars.map(id =>
              pillars.find(p => p.id === id)?.title
            ).join(', ')}</p>
          </motion.div>
        )}

        <motion.div
          className="footer-note"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 1, duration: 0.8 }}
        >
          <p>✓ Your information is private and safe</p>
          <p>✓ You can pause or skip questions anytime</p>
          <p>✓ No judgments, just support</p>
        </motion.div>
      </div>
    </div>
  )
}

export default LandingPage
