import { BoltIcon, ChartIcon, ShieldIcon, SparkIcon } from './Icons.jsx'
import PhotoPicker from './PhotoPicker.jsx'
import RunBar from './RunBar.jsx'
import SizePicker from './SizePicker.jsx'

const FEATURES = [
  ['g', ChartIcon, 'Gauss-Seidel propio', 'Método iterativo programado desde cero, sin interpolación de OpenCV.'],
  ['p', SparkIcon, 'Compara métodos', 'Pixelado, bilineal y bicúbica frente a Gauss-Seidel.'],
  ['a', BoltIcon, 'Resultados medibles', 'MSE, PSNR, SSIM y gráfica de convergencia por iteración.'],
  ['b', ShieldIcon, 'Tu privacidad primero', 'Tus fotos se eliminan automáticamente a las 24 h.'],
]

export default function HomePage({ params, setParams, file, setFile, sample, setSample, ready, loading, onRun, onCancel, goSettings }) {
  return (
    <div className="home">
      <div>
        <section className="hero">
          <h1>Amplía tus fotos <em>sin pixelado</em></h1>
          <p className="lead">Sube una foto y deja que Pixa calcule los píxeles que faltan con Gauss-Seidel.</p>
          <div className="rule" aria-hidden="true" />
        </section>

        <section className="dropcard" aria-label="Subir foto">
          <PhotoPicker {...{ file, setFile, sample, setSample }} />
          <SizePicker {...{ params, setParams, file, sample }} />
          <RunBar {...{ ready, loading, onRun, onCancel }} />
          <p className="params-summary">
            Ajustes: {params.scale}× · {params.vecinos} vecinos · ε<sub>s</sub> {params.eps_s} % · {params.channel === 'rgb' ? 'RGB' : 'grises'}.{' '}
            <button className="linkbtn" onClick={goSettings}>Cambiar</button>
          </p>
        </section>

        <section className="features" aria-label="Qué ofrece">
          {FEATURES.map(([tone, Icon, title, text]) => (
            <article className="feature" key={title}>
              <div className={`fi ${tone}`}><Icon /></div>
              <b>{title}</b>
              <span>{text}</span>
            </article>
          ))}
        </section>
      </div>
    </div>
  )
}
