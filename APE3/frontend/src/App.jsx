import { useState, useEffect } from 'react';
import './App.css';

function App() {
  const [saldo, setSaldo] = useState(0);
  const [logs, setLogs] = useState([]);

  const obtenerSaldo = async () => {
    try {
      const res = await fetch('http://localhost:8080/api/cajero/saldo');
      const data = await res.json();
      setSaldo(data);
    } catch (e) {
      console.error("Error al conectar con el backend", e);
    }
  };

  useEffect(() => {
    obtenerSaldo();
    agregarLog("Sistema inicializado. Mutex (ReentrantLock) listo para coordinar la exclusión mutua.");
  }, []);

  const agregarLog = (mensaje) => {
    const hora = new Date().toLocaleTimeString();
    setLogs(prev => [{ hora, mensaje }, ...prev]);
  };

  const ejecutarSimulacionCompleta = async () => {
    try {
      const res = await fetch('http://localhost:8080/api/cajero/simular-practica', { method: 'POST' });
      const text = await res.text();
      agregarLog(`⚡ SIMULACIÓN CONCURRENTE LANZADA: Hilos 1, 2 y 3 ejecutados en paralelo.`);
      setTimeout(obtenerSaldo, 500);
    } catch (e) {
      agregarLog(` Error al conectar con el servidor para la simulación.`);
    }
  };

  const reiniciarSaldo = async () => {
    try {
      const res = await fetch('http://localhost:8080/api/cajero/reiniciar', { method: 'POST' });
      const text = await res.text();
      agregarLog(` ${text}`);
      obtenerSaldo();
    } catch (e) {
      agregarLog(` Error al reiniciar el saldo.`);
    }
  };

  return (
    <>
      <section className="panel">
        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', width: '100%' }}>

          <div className="actions" style={{ display: 'flex', gap: '12px', flexWrap: 'wrap' }}>
            <button 
              onClick={ejecutarSimulacionCompleta} 
              style={{ background: '#3b82f6', color: 'white', border: 'none', padding: '14px 24px', borderRadius: '3px', fontWeight: 'bold', cursor: 'pointer', flex: '1', minWidth: '220px' }}
            >
              <span> Ejecutar Simulación Concurrente (P1, P2, P3)</span>
            </button>
            <button 
              onClick={reiniciarSaldo} 
              style={{ background: '#64748b', color: 'white', border: 'none', padding: '14px 20px', borderRadius: '3px', fontWeight: 'bold', cursor: 'pointer' }}
            >
              <span> Reiniciar Saldo ($1000)</span>
            </button>
          </div>
        </div>
      </section>

      <section className="metricas">
        <div className="card">
          <div className="card-tag">Saldo Actual</div>
          <div className="card-value">${Number(saldo).toFixed(2)}</div>
          <div className="card-label">Recurso compartido protegido</div>
        </div>
        <div className="card">
          <div className="card-tag">Base Inicial</div>
          <div className="card-value">$1000.00</div>
          <div className="card-label">Valor de referencia inicial</div>
        </div>
      </section>

      <section className="log-section">
        <div className="log-header">
          <h2>Bitácora de operaciones concurrentes</h2>
          <span className="card-tag">{logs.length} eventos registrados</span>
        </div>
        <div className="log-container">
          {logs.map((log, index) => (
            <div className="log-entry" key={index}>
              <span className="hora">[{log.hora}]</span>
              <span className="msg">{log.mensaje}</span>
            </div>
          ))}
        </div>
      </section>
    </>
  );
}

export default App;