import { Component } from 'react'

// Un fallo de la interfaz muestra un aviso en vez de dejar la pantalla en blanco.
export default class ErrorBoundary extends Component {
  state = { failed: false }

  static getDerivedStateFromError() {
    return { failed: true }
  }

  render() {
    if (!this.state.failed) return this.props.children
    return (
      <div className="error" role="alert" style={{ margin: 24 }}>
        Algo salió mal en la pantalla.{' '}
        <button className="btn ghost inline" onClick={() => window.location.reload()}>Recargar</button>
      </div>
    )
  }
}
