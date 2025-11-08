import { motion } from 'framer-motion';
import { useNavigate } from 'react-router-dom';

const ChatPage = () => {
  const navigate = useNavigate();

  return (
    <div style={{
      minHeight: '100vh',
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      display: 'flex',
      flexDirection: 'column',
      alignItems: 'center',
      padding: '2rem'
    }}>
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        style={{
          width: '100%',
          maxWidth: '1400px',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          marginBottom: '1.5rem',
          color: 'white'
        }}
      >
        <button
          onClick={() => navigate('/')}
          style={{
            background: 'rgba(255, 255, 255, 0.2)',
            backdropFilter: 'blur(10px)',
            border: '1px solid rgba(255, 255, 255, 0.3)',
            color: 'white',
            padding: '0.75rem 1.5rem',
            borderRadius: '50px',
            cursor: 'pointer',
            fontSize: '1rem',
            fontWeight: '600',
            transition: 'all 0.3s ease'
          }}
          onMouseOver={(e) => {
            e.currentTarget.style.background = 'rgba(255, 255, 255, 0.3)';
          }}
          onMouseOut={(e) => {
            e.currentTarget.style.background = 'rgba(255, 255, 255, 0.2)';
          }}
        >
          ← Back to Home
        </button>

        <div style={{ textAlign: 'center' }}>
          <h1 style={{ fontSize: '2rem', margin: 0, textShadow: '2px 2px 4px rgba(0,0,0,0.2)' }}>
            🏠 CHYP Intake Chat
          </h1>
          <p style={{ margin: '0.5rem 0 0 0', opacity: 0.9 }}>
            AI-Powered Resource Matching
          </p>
        </div>

        <div style={{ width: '150px' }} /> {/* Spacer for centering */}
      </motion.div>

      {/* Gradio iframe container */}
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ delay: 0.2 }}
        style={{
          width: '100%',
          maxWidth: '1400px',
          height: 'calc(100vh - 150px)',
          backgroundColor: 'rgba(255, 255, 255, 0.95)',
          borderRadius: '20px',
          boxShadow: '0 20px 60px rgba(0, 0, 0, 0.3)',
          overflow: 'hidden',
          border: '2px solid rgba(255, 255, 255, 0.5)'
        }}
      >
        <iframe
          src="http://localhost:7860"
          title="CHYP Intake Chat"
          style={{
            width: '100%',
            height: '100%',
            border: 'none',
            borderRadius: '20px'
          }}
          allow="microphone; camera"
        />
      </motion.div>

      {/* Footer note */}
      <motion.p
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.4 }}
        style={{
          marginTop: '1rem',
          color: 'white',
          fontSize: '0.9rem',
          opacity: 0.8,
          textAlign: 'center'
        }}
      >
        Your conversation is private and secure. You control what information you share.
      </motion.p>
    </div>
  );
};

export default ChatPage;
