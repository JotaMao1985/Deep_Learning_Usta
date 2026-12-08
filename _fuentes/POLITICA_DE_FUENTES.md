# Política de fuentes del material

Vigente desde el 2026-11-22. Aplica a los tres módulos, a sus notas Markdown y a todo lo
que se publique con ellos. Su propósito es uno: que **cada afirmación del material pueda
rastrearse** hasta una fuente leída, una ejecución, una cuenta a la vista o una
declaración expresa de que el dato es inventado.

Adaptada de la política del curso de Lógica de Programación Financiera (2026-11-10).

## 1. Las seis clases de afirmación

Toda afirmación fáctica pertenece a una de estas clases. La clase se registra; no se supone.

| Clase | Qué es | Cómo se ve en el material |
|---|---|---|
| **Citada** | Depende de una fuente externa: una fecha, una autoría, una cifra de un artículo (error de un modelo, tamaño de un conjunto de datos), una definición atribuida, el comportamiento documentado de un framework. | `<Cita>` con localizador junto a la afirmación. |
| **Ejecutada** | Es la salida de un cuaderno del curso o de una simulación del propio material. | La salida está a la vista y se puede reproducir (cuaderno, `?selftest=1`). |
| **Derivada** | Sale de una cuenta o una deducción que el propio texto muestra. | La cuenta está a la vista y cuadra. |
| **Ilustrativa** | Caso, cifra o conjunto de datos inventados para enseñar. | Declarada como tal; el texto no la presenta como real. |
| **Criterio del docente** | Recomendación u opinión profesional (cuándo conviene una arquitectura, umbrales orientativos). | Redactada como tal («conviene», «en este curso», «como orden de magnitud»), no como hecho. |
| **Remisión** | Dice qué trata otro capítulo o qué pide el syllabus. | Nombra el destino; no lleva cita. Se coteja con su destino y se anota la fecha del cotejo. |

Lo que no cabe en ninguna clase **se reescribe o se quita**. Una frase como «la mayoría
de las empresas…» o «el modelo más usado…» es una afirmación sobre el mundo: o se
respalda, o se convierte en criterio del docente, o se va.

## 2. Qué cuenta como fuente

En este orden de preferencia:

1. **El artículo o libro original**, leído en una copia abierta legítima: arXiv, actas
   abiertas (NeurIPS, ICML/PMLR, ICLR, CVF), la página del autor o de la editorial.
2. **Libros de texto de acceso abierto**: Goodfellow, Bengio y Courville (2016); Zhang
   et al., *Dive into Deep Learning*; Prince (2023); Bishop y Bishop (2024, lectura en
   línea); Nielsen (2015).
3. **Documentación oficial de los frameworks** (PyTorch, TensorFlow, Keras, ONNX), con
   versión y fecha de consulta.
4. **La entidad dueña del dato**, cuando la afirmación es sobre ella o sobre sus datos
   (INS, IDEAM, DNP, DANE, Cenicafé).

**No respaldan una afirmación**: Wikipedia, blogs, foros, tutoriales, videos, notas de
prensa, salidas de un modelo de IA ni lo que un modelo «recuerda». Pueden ayudar a
encontrar la fuente y pueden recomendarse en una lista aparte, sin atribuirles nada.

**Excepción acotada: tutoriales de los sitios oficiales** (decisión del docente,
2026-12-08). Un tutorial publicado en el sitio oficial de un framework (por ejemplo,
`docs.pytorch.org/tutorials` o `tensorflow.org/tutorials`) puede respaldar **cómo se usa
una API**: qué hace una función, en qué orden se llama, qué pide y qué devuelve, y lo
que el propio tutorial hace en su ejemplo. Se cita con versión y fecha de consulta, como
la documentación. **No respalda** hechos generales del área, cifras de rendimiento ni
explicaciones de por qué algo funciona: eso va por el artículo, el libro o la referencia
de la API. Los tutoriales de terceros siguen sin respaldar nada.

**Solo acceso abierto** (decisión del docente, 2026-11-22). Un clásico que no se pudo
leer —un artículo de pago, un libro sin copia abierta— no se cita: la afirmación se
respalda con una fuente abierta que sí se leyó, con su página o sección, y el clásico va
a «Para profundizar».

## 3. Cuándo se puede citar

| Nivel | Condición |
|---|---|
| `metadatos` | Su identificador (DOI, ISBN, arXiv o URL oficial) resuelve y los datos bibliográficos se copiaron de ahí. |
| `leida` | Alguien leyó el pasaje pertinente y lo dejó copiado, con página o sección, en el registro privado. |
| `confirmada` | El docente cotejó el pasaje. |

**Solo se cita una fuente en nivel `leida` o superior**, y cada cita lleva
**localizador**: página, sección, figura o tabla.

**Dónde va la cita.** Respalda lo que está antes de ella dentro de su oración, y nada
más. Lo que el material añade —una recomendación, una consecuencia, lo que muestra una
simulación— va después de la cita o en otra oración.

**La fuente manda sobre la frase.** Si el pasaje dice menos que la afirmación, se cambia
la afirmación, no se estira el pasaje. Un «primero», un «siempre», una cifra o una
relación causal que el pasaje no trae necesitan otra fuente o redactarse como criterio
del docente.

**Varias fuentes para una frase.** Una cita por fuente, seguidas, y cada una respalda su
parte.

## 4. De dónde sale la lista de referencias

- La biblioteca del curso está en Zotero, colección `Docencia/1875 Deep Learning`. Una
  referencia solo existe si está allí.
- `_fuentes/referencias.json` es la exportación de esa colección. No se edita a mano.
- Las listas de referencias de cada capítulo se generan; nunca se escriben a mano.
- «Para profundizar» lista las obras que el capítulo recomienda y no cita. Una obra no
  puede estar en las dos listas.
- Una URL lleva fecha de consulta. Una norma lleva número, año y entidad que la expide.

## 5. Datos, cifras y figuras

- Toda figura lleva pie con su procedencia: una fuente citada, «elaboración propia» o
  «elaboración propia con datos ilustrativos».
- Una cifra del mundo real lleva fuente **y fecha**. Si va a envejecer (usuarios de un
  producto, tamaño del mayor modelo, precio de una GPU), el texto dice a qué fecha
  corresponde.
- Un resultado de un artículo se cita con las condiciones en que se obtuvo: conjunto de
  datos, métrica y, si aplica, si es un modelo o un ensamble.

## 6. Las dos representaciones

El material vive en el HTML interactivo y en las notas Markdown de la bóveda, mantenidas
a mano. Una afirmación citada lleva la **misma clave y el mismo localizador** en las
dos. En las notas, la cita es un enlace a la nota de la fuente:
`[[investigacion/fuentes/lecun2015deep|(LeCun et al., 2015, p. 436)]]`.

## 7. Lo que revisa la máquina y lo que no

`verificar_citas.js` comprueba que toda clave citada exista, que cada cita tenga
localizador y fila en el registro, que su ancla siga en el HTML, que la fuente esté en
nivel `leida` y que las claves de cada capítulo coincidan entre el HTML y la nota.

No puede comprobar que el pasaje diga lo que el material le atribuye. Eso lo hace una
lectura independiente: quien verifica recibe la afirmación y el pasaje, no el borrador
ni el razonamiento de quien escribió. Una frase marcada «parcial» se corrige y se vuelve
a leer; antes de cerrar un capítulo se leen todas sus citas de una vez, sobre el texto
final.

## 8. Registro

- **Privado** (bóveda, `investigacion/afirmaciones/`): una nota por afirmación, con el
  texto del material, el extracto de la fuente, el juicio y la acción.
- **Público** (`_fuentes/afirmaciones/`): una fila por cita, con el identificador, el
  ancla literal en el HTML, la clave, el localizador, quién y cuándo la leyó y la huella
  del extracto. No lleva el texto del extracto.
