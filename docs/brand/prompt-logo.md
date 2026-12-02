# Prompt para generar el logo ilustrado de Gauss Lens

Estilo de referencia: emblema ilustrado "pan & tradición" (pintura digital cálida, letras script en dos tonos, elementos decorativos alrededor, subtítulo en mayúsculas con trazo ondulado).

## Prompt (español)

> Logotipo tipo emblema ilustrado para una aplicación de matemáticas e imágenes llamada **"Gauss Lens"**, con el lema **"ZOOM SIN PIXELADO CON GAUSS-SEIDEL"**. Composición circular, centrada y simétrica sobre **fondo transparente**. En el centro, una **lupa grande** ilustrada con aspecto de pintura digital cálida y detallada: su lente muestra la **mitad izquierda como píxeles cuadrados bien marcados** y la **mitad derecha como un degradé suave y continuo** de turquesa (#2dd4bf) a azul (#3b82f6), como si los bloques se disolvieran en una imagen nítida. Alrededor de la lupa, una **cuadrícula de píxeles que se desvanece**, pequeñas flechas circulares que sugieren iteración, símbolos matemáticos sutiles (Σ, ∇², u[i,j]) y hojas de laurel estilizadas en verde esmeralda a ambos lados, con puntos y destellos decorativos como confeti en turquesa, azul y ámbar (#f5b942). Debajo, el nombre en **tipografía script caligráfica gruesa, de trazo fluido**, en dos tonos: **"Gauss"** en azul marino profundo (#12263a) y **"Lens"** en turquesa (#0f9d8f), con un remate ondulado que subraya el nombre y envuelve el lema. El lema en **mayúsculas, sans-serif, color ámbar oscuro**, entre dos puntos decorativos. Una pequeña sombra elíptica suave bajo todo el conjunto. Estilo: ilustración artesanal con volumen y luces suaves, colores saturados pero armónicos, bordes limpios, alta legibilidad, aspecto profesional de marca. Formato cuadrado 1:1, 1024×1024, PNG con transparencia.

## Prompt (English, for Midjourney / DALL·E / Ideogram / Firefly)

> Illustrated emblem logo for a math-and-imaging app called "Gauss Lens", tagline "ZOOM SIN PIXELADO CON GAUSS-SEIDEL". Centered, symmetric, circular composition on a transparent background. A large hand-painted magnifying glass in the middle: its lens is split — the left half shows crisp square pixels, the right half is a smooth continuous gradient from teal (#2dd4bf) to blue (#3b82f6), as if blocks dissolve into a sharp image. Around it: a fading pixel grid, small circular iteration arrows, subtle math symbols (Σ, ∇², u[i,j]), stylized emerald laurel leaves on both sides, confetti dots and sparkles in teal, blue and amber (#f5b942). Below, the name in bold flowing calligraphic script, two-tone: "Gauss" in deep navy (#12263a), "Lens" in teal (#0f9d8f), with a swooping underline that wraps the tagline. Tagline in uppercase sans-serif, dark amber, between two decorative dots. Soft elliptical ground shadow. Warm digital-painting style with soft volume and highlights, saturated yet harmonious colors, clean edges, highly legible, professional brand look. Square 1:1, 1024×1024, PNG, transparent background.

## Prompt negativo

> texto ilegible, letras deformes, ortografía incorrecta, fondo con textura, fotografía realista, marca de agua, bordes borrosos, demasiados elementos, colores neón saturados, sombras duras, lupa rota o duplicada

## Consejos

- Los generadores de imágenes suelen **deformar el texto**. Estrategia recomendada: genera el emblema **sin texto** (quita "name/tagline" del prompt) y añade "Gauss Lens" con una fuente script real (por ejemplo *Pacifico*, *Yellowtail* o *Kaushan Script*, todas gratuitas en Google Fonts) en Figma, Canva o Inkscape.
- Pide 4 variantes y elige la más legible a 64 px: un logo debe leerse pequeño.
- Guarda también una versión **simple, de un solo color** (para favicon y cabecera). El símbolo vectorial actual está en `docs/brand/logo-mark.svg`.
- Si se quiere reemplazar el logo de la interfaz, exporta el símbolo como SVG o PNG y cambia `frontend/src/components/Logo.jsx` y `frontend/public/favicon.svg`.
