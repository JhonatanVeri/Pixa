// Botón principal: ejecutar / cancelar, con la ayuda contextual que corresponde.
export default function RunBar({ ready, loading, onRun, onCancel }) {
  return (
    <div className="runbar">
      {loading ? (
        <button className="btn" onClick={onCancel}><span className="spinner" />Cancelar</button>
      ) : (
        <button className="btn" disabled={!ready} onClick={onRun}>Ejecutar Gauss-Seidel</button>
      )}
      <span className="hint">
        {ready ? <>Atajo: <kbd>Ctrl</kbd> + <kbd>Enter</kbd></> : 'Elige o sube una foto para poder ejecutar.'}
      </span>
    </div>
  )
}
