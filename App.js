import React, { useState, useEffect, useRef } from 'react';
import { createRoot } from 'react-dom/client';

const App = () => {
  const [moves, setMoves] = useState([]);
  const [insight, setInsight] = useState("Wait for opponent...");
  const ws = useRef(null);
  const playerID = useRef(`Samurai_${Math.floor(Math.random() * 1000)}`);

  useEffect(() => {
    // Connect to your FastAPI Python backend
    ws.current = new WebSocket(`ws://localhost:8000/ws/${playerID.current}`);
    
    ws.current.onmessage = (event) => {
      const data = JSON.parse(event.data);
      setMoves((prev) => [...prev, `${data.player} used ${data.move.toUpperCase()}!`]);
      setInsight(data.ai_insight);
    };

    return () => ws.current.close();
  }, []);

  const sendMove = (move) => {
    if (ws.current.readyState === WebSocket.OPEN) {
      ws.current.send(JSON.stringify({ move }));
    }
  };

  return (
    <div style={{ backgroundColor: '#1a1a1a', color: '#00ff41', height: '100vh', padding: '20px', fontFamily: 'monospace' }}>
      <h1 style={{ borderBottom: '2px solid #00ff41' }}>{playerID.current} // DOJO_OS</h1>
      
      <div style={{ border: '2px solid #00ff41', padding: '15px', height: '300px', overflowY: 'auto', marginBottom: '20px', background: '#000' }}>
        {moves.length === 0 && <p>{'>'}  Waiting for first strike...</p>}
        {moves.map((m, i) => <p key={i}>{'>'}  {m}</p>)}
      </div>

      <div style={{ color: '#ff00ff', fontWeight: 'bold', marginBottom: '20px' }}>
        [HMC_PROBABILITY_LENS]: {insight}
      </div>

      <div style={{ display: 'flex', gap: '15px' }}>
        <button onClick={() => sendMove('strike')} style={btnStyle}>STRIKE</button>
        <button onClick={() => sendMove('block')} style={btnStyle}>BLOCK</button>
        <button onClick={() => sendMove('parry')} style={btnStyle}>PARRY</button>
      </div>
    </div>
  );
};

const btnStyle = {
  background: '#00ff41',
  color: '#000',
  border: 'none',
  padding: '10px 20px',
  cursor: 'pointer',
  fontWeight: 'bold'
};

// Mount the app
const container = document.getElementById('root');
const root = createRoot(container);
root.render(<App />);