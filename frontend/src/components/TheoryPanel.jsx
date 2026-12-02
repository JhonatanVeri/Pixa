const N = 8
const S = 2

export default function TheoryPanel() {
  return (
    <div>
      <h2 style={{ marginBottom: 8 }}>Cómo funciona</h2>
      <p>Para ampliar una foto M×N al doble se crea una matriz 2M×2N. Los píxeles originales se colocan en las filas y columnas pares y <b>no cambian</b> (máscara B = 0). Los huecos entre ellos (el 75 %) son incógnitas (B = 1) que se calculan con Gauss-Seidel.</p>
      <div className="grid2">
        <div>
          <h3>Máscara en una rejilla {N}×{N} (zoom {S}×)</h3>
          <div className="maskgrid" style={{ '--n': N, marginTop: 10 }} aria-label="Ejemplo de máscara B">
            {Array.from({ length: N * N }, (_, i) => {
              const known = Math.floor(i / N) % S === 0 && (i % N) % S === 0
              return <div key={i} className={known ? 'k' : 'u'}>{known ? 'B=0' : '1'}</div>
            })}
          </div>
        </div>
        <div>
          <h3>Ecuación de cada incógnita</h3>
          <div className="eq" style={{ marginTop: 10 }}>u[i,j] = (u[i-1,j] + u[i+1,j] + u[i,j-1] + u[i,j+1]) / 4</div>
          <p>Con 8 vecinos se suman también las 4 diagonales y se divide entre 8.</p>
          <div className="eq">ε<sub>a</sub> = | u<sup>(k)</sup> − u<sup>(k−1)</sup> | / (u<sup>(k)</sup> + 10⁻⁸) · 100 %</div>
          <p>Se itera hasta que el mayor ε<sub>a</sub> de la imagen sea menor que la tolerancia ε<sub>s</sub> o se llegue al máximo de iteraciones.</p>
        </div>
      </div>
      <div className="note"><b>Actualización inmediata:</b> el vecino de arriba y el de la izquierda ya traen su valor nuevo de la misma vuelta; el de abajo y el de la derecha, el de la vuelta anterior. Eso es lo que distingue a Gauss-Seidel de Jacobi.</div>
      <div className="note"><b>Convergencia:</b> cada incógnita forma una ecuación 4u − (vecinos) = 0 con diagonal dominante, y como la máscara conecta con píxeles conocidos, el método converge siempre.</div>
      <div className="note"><b>Bordes:</b> un vecino fuera de la imagen se sustituye por el píxel del borde, de modo que la última fila y columna también se calculan.</div>
      <div className="note warn"><b>Métricas:</b> MSE (menor es mejor), PSNR en dB (mayor es mejor; &gt; 30 buena, &gt; 40 excelente) y SSIM (más cercano a 1 es mejor). Se miden frente a la foto original en el modo «Evaluar».</div>
    </div>
  )
}
