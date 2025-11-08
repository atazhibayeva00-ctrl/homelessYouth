import { motion } from 'framer-motion';
import { useNavigate } from 'react-router-dom';

const WelcomePage = () => {
  const navigate = useNavigate();

  return (
    <div style={{
      minHeight: '100vh',
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      position: 'relative',
      overflow: 'hidden',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      padding: '2rem'
    }}>
      {/* Cute floating animations in background */}
      <FloatingElements />

      {/* Main content */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8 }}
        style={{
          maxWidth: '800px',
          textAlign: 'center',
          color: 'white',
          zIndex: 10,
          position: 'relative'
        }}
      >
        {/* Logo/Icon */}
        <motion.div
          initial={{ scale: 0 }}
          animate={{ scale: 1 }}
          transition={{ delay: 0.2, type: 'spring', stiffness: 200 }}
          style={{
            fontSize: '4rem',
            marginBottom: '2rem'
          }}
        >
          🏠
        </motion.div>

        {/* Title */}
        <motion.h1
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
          style={{
            fontSize: '3.5rem',
            fontWeight: 'bold',
            marginBottom: '1.5rem',
            textShadow: '2px 2px 4px rgba(0,0,0,0.2)'
          }}
        >
          California Homeless Youth Project
        </motion.h1>

        {/* Mission Statement */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.6 }}
          style={{
            fontSize: '1.3rem',
            lineHeight: '1.8',
            marginBottom: '3rem',
            backgroundColor: 'rgba(255, 255, 255, 0.1)',
            backdropFilter: 'blur(10px)',
            padding: '2rem',
            borderRadius: '20px',
            border: '1px solid rgba(255, 255, 255, 0.2)'
          }}
        >
          <p style={{ marginBottom: '1rem' }}>
            <strong>Our Mission:</strong> Transforming how youth experiencing homelessness
            access critical services through AI-powered, trauma-informed support.
          </p>
          <p style={{ fontSize: '1.1rem' }}>
            We believe every young person deserves dignity, agency, and seamless access
            to the resources they need—whether it's shelter, food, or education support.
          </p>
        </motion.div>

        {/* Get Started Button */}
        <motion.button
          initial={{ opacity: 0, scale: 0.8 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.8, type: 'spring', stiffness: 200 }}
          whileHover={{ scale: 1.05, boxShadow: '0 10px 40px rgba(0,0,0,0.3)' }}
          whileTap={{ scale: 0.95 }}
          onClick={() => navigate('/chat')}
          style={{
            fontSize: '1.5rem',
            fontWeight: 'bold',
            padding: '1.2rem 3rem',
            backgroundColor: 'white',
            color: '#667eea',
            border: 'none',
            borderRadius: '50px',
            cursor: 'pointer',
            boxShadow: '0 8px 30px rgba(0,0,0,0.2)',
            transition: 'all 0.3s ease'
          }}
        >
          Get Started →
        </motion.button>

        {/* Subtext */}
        <motion.p
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 1 }}
          style={{
            marginTop: '2rem',
            fontSize: '0.95rem',
            opacity: 0.9
          }}
        >
          Safe • Confidential • Built with youth, for youth
        </motion.p>
      </motion.div>
    </div>
  );
};

// Cute floating background elements
const FloatingElements = () => {
  const elements = [
    { emoji: '✨', size: 40, delay: 0 },
    { emoji: '🌟', size: 50, delay: 0.5 },
    { emoji: '💙', size: 45, delay: 1 },
    { emoji: '🌈', size: 55, delay: 1.5 },
    { emoji: '🦋', size: 40, delay: 2 },
    { emoji: '🌸', size: 35, delay: 2.5 },
    { emoji: '☁️', size: 60, delay: 3 },
    { emoji: '⭐', size: 30, delay: 3.5 },
  ];

  return (
    <>
      {elements.map((el, index) => (
        <motion.div
          key={index}
          initial={{
            x: Math.random() * window.innerWidth,
            y: -100,
            opacity: 0
          }}
          animate={{
            y: window.innerHeight + 100,
            opacity: [0, 1, 1, 0],
            rotate: [0, 360]
          }}
          transition={{
            duration: 15 + Math.random() * 10,
            delay: el.delay,
            repeat: Infinity,
            ease: 'linear'
          }}
          style={{
            position: 'absolute',
            fontSize: `${el.size}px`,
            left: `${Math.random() * 100}%`,
            pointerEvents: 'none',
            filter: 'drop-shadow(2px 2px 4px rgba(0,0,0,0.2))'
          }}
        >
          {el.emoji}
        </motion.div>
      ))}

      {/* Floating bubbles */}
      {[...Array(8)].map((_, i) => (
        <motion.div
          key={`bubble-${i}`}
          initial={{
            x: Math.random() * window.innerWidth,
            y: window.innerHeight + 50
          }}
          animate={{
            y: -100,
            x: Math.random() * window.innerWidth
          }}
          transition={{
            duration: 20 + Math.random() * 10,
            delay: i * 1.5,
            repeat: Infinity,
            ease: 'easeInOut'
          }}
          style={{
            position: 'absolute',
            width: `${50 + Math.random() * 100}px`,
            height: `${50 + Math.random() * 100}px`,
            borderRadius: '50%',
            background: 'rgba(255, 255, 255, 0.1)',
            backdropFilter: 'blur(5px)',
            border: '1px solid rgba(255, 255, 255, 0.2)',
            pointerEvents: 'none'
          }}
        />
      ))}
    </>
  );
};

export default WelcomePage;
