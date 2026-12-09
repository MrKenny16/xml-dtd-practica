# Práctica XML y DTD

## Objetivo

Diseñar, estructurar y validar documentos XML bien formados utilizando definiciones DTD internas y externas, aplicando cardinalidades, restricciones de atributos y pruebas negativas, mientras se gestiona de forma incremental el historial de desarrollo mediante Git y GitHub.

Además, el repositorio incluye un programa interactivo en Python ([main.py](main.py)) que permite al usuario validar todos los documentos, inspeccionar archivos, ejecutar pruebas negativas y generar nuevos documentos XML de forma interactiva.

---

## Ejecución del programa interactivo

Requisitos: Python 3 y `lxml` (`pip install lxml`).

```bash
python main.py
```

Opciones disponibles en el menú interactivo:
1. Validar todos los documentos XML de la práctica.
2. Inspeccionar el contenido de cualquier XML o DTD y verificar su validez.
3. Ejecutar pruebas negativas en memoria sin alterar los archivos del repositorio.
4. Crear nuevos documentos XML (`pedido`, `nota`, `matricula`) ingresando datos por teclado y validarlos al instante.
5. Validar cualquier archivo XML externo indicando su ruta y modo DTD.

---

## Ejercicio 1: Pedido

Archivo: `ejercicio1/pedido.xml`

### Modelo propuesto

| Información  | Valor identificado | Elemento XML propuesto |
|--------------|--------------------|------------------------|
| Destinatario | Laura Martínez Gómez | `<destinatario>` |
| Artículo | Teclado Mecánico Inalámbrico (cantidad: 2) | `<articulo cantidad="2">` |
| Dirección | Avenida de la Constitución, 42, 3, B | `<direccion>` (`<calle>`, `<numero>`, `<piso>`, `<letra>`) |
| Fecha | 2026-12-15 | `<fecha_entrega>` |

Jerarquía propuesta:

```text
pedido (@id)
├── destinatario
├── articulo (@cantidad)
├── direccion
│   ├── calle
│   ├── numero
│   ├── piso
│   └── letra
└── fecha_entrega
```

### Decisiones de diseño

1. **¿Conviene almacenar la dirección como un único texto?**  
   No conviene si se requiere consultar, filtrar, ordenar o validar partes específicas de la dirección de entrega.
2. **¿Qué ventajas tendría separar sus componentes?**  
   Permite acceder de manera independiente a `<calle>`, `<numero>`, `<piso>` y `<letra>`, facilita búsquedas por calle o edificio, evita ambigüedades de formato y simplifica la integración con sistemas de logística.
3. **¿Cómo debería almacenarse una fecha para facilitar su procesamiento?**  
   En formato estándar ISO 8601 (`YYYY-MM-DD`, por ejemplo `2026-12-15`), ya que permite ordenamiento lexicográfico directo, comparación cronológica y conversión sin ambigüedad entre regiones.
4. **¿Qué información podría ser atributo y cuál elemento?**  
   Metadatos o identificadores cortos y escalares como `id` en `<pedido>` o `cantidad` en `<articulo>` funcionan bien como atributos; los datos principales, compuestos o descriptivos (`destinatario`, `direccion`, `fecha_entrega`) deben representarse como elementos.

---

## Ejercicio 2: Nota

### DTD externo

Archivos: `ejercicio2/nota.xml` y `ejercicio2/nota.dtd`

Análisis de estructura:
1. **¿Cuál es el elemento raíz?** `<nota>`.
2. **¿Cuántas veces aparece `para`?** Una sola vez, como primer hijo obligatorio.
3. **¿El orden de los elementos es significativo?** Sí; en DTD la secuencia `(para, de, titulo, contenido)` exige exactamente ese orden.
4. **¿Los elementos contienen otros elementos o solamente texto?** `<nota>` contiene elementos hijos; `para`, `de`, `titulo` y `contenido` contienen únicamente texto (`#PCDATA`).

| Elemento | Contenido esperado | Declaración DTD |
|----------|--------------------|-----------------|
| `nota` | elementos | `<!ELEMENT nota (para, de, titulo, contenido)>` |
| `para` | texto | `<!ELEMENT para (#PCDATA)>` |
| `de` | texto | `<!ELEMENT de (#PCDATA)>` |
| `titulo` | texto | `<!ELEMENT titulo (#PCDATA)>` |
| `contenido` | texto | `<!ELEMENT contenido (#PCDATA)>` |

### DTD interno

Archivo: `ejercicio2/nota-interno.xml`

| Característica | DTD interno | DTD externo |
|----------------|-------------|-------------|
| Ubicación | Dentro de `<!DOCTYPE ... [ ... ]>` en el mismo XML | En un archivo `.dtd` separado referenciado con `SYSTEM` |
| Reutilizable entre XML | No, solo aplica al archivo que lo contiene | Sí, múltiples XML pueden compartir el mismo `.dtd` |
| Archivo adicional | No requiere archivo extra | Sí requiere mantener el archivo `.dtd` |
| Conveniente para un único documento | Sí | Opcional, aunque útil si crecerá en el futuro |
| Conveniente para muchos documentos | No, obliga a duplicar reglas | Sí, centraliza la definición y el mantenimiento |

### Pruebas realizadas

Validación positiva de `ejercicio2/nota.xml` y `ejercicio2/nota-interno.xml`: ambos resultaron bien formados y válidos.

Pruebas negativas registradas con `git diff` y revertidas con `git restore`:

| Modificación | ¿Bien formado? | ¿Válido? | ¿Por qué? |
|--------------|----------------|----------|-----------|
| Cambiar `<para>` por `<destinatario>` | Sí | No | `No declaration for element destinatario`: `<destinatario>` no está declarado en el DTD y falta `<para>`. |
| Intercambiar orden de `<para>` y `<de>` | Sí | No | `Element nota content does not follow the DTD, expecting (para , de , titulo , contenido), got (de para titulo contenido )`: incumple la secuencia estricta. |
| Agregar `<telefono>5551234567</telefono>` | Sí | No | `No declaration for element telefono`: el DTD de `nota` no admite ese elemento. |

---

## Ejercicio 3: Matrícula

Archivos: `ejercicio3/matricula.xml`, `ejercicio3/matricula.dtd` y `ejercicio3/matricula-interno.xml` (desarrollado en la rama `dtd-interno-matricula` e integrado en `master`).

### Modelo

```text
matricula
├── personal
│   ├── dni
│   ├── nombre
│   ├── titulacion
│   ├── curso_academico
│   └── domicilios
│       └── domicilio+ (@tipo)
└── pago
    └── tipo_matricula
```

- **Elementos compuestos:** `matricula`, `personal`, `domicilios`, `pago`.
- **Elementos simples (`#PCDATA`):** `dni`, `nombre`, `titulacion`, `curso_academico`, `domicilio`, `tipo_matricula`.
- **Elemento repetible:** `domicilio`.
- **Atributo restringido:** `tipo` en `<domicilio>`.

### Cardinalidad

| Símbolo | Significado |
|---------|-------------|
| `?` | cero o uno |
| `*` | cero o más |
| `+` | uno o más |

Para cumplir el requisito de **al menos un domicilio**, se utiliza el operador `+`:

```dtd
<!ELEMENT domicilios (domicilio+)>
```

Prueba al eliminar temporalmente todos los `<domicilio>`:
- **¿XML bien formado?** Sí.
- **¿XML válido?** No.
- **¿Por qué?** `Element domicilios content does not follow the DTD, expecting (domicilio)+, got ()`: el DTD exige al menos un elemento `<domicilio>`.

### Restricción del atributo `tipo`

```dtd
<!ATTLIST domicilio tipo (familiar|habitual) #REQUIRED>
```

### DTD externo

`ejercicio3/matricula.xml` referencia `<!DOCTYPE matricula SYSTEM "matricula.dtd">` y supera la validación DTD.

### DTD interno

`ejercicio3/matricula-interno.xml` incluye las declaraciones `<!ELEMENT ...>` y `<!ATTLIST ...>` dentro del bloque `<!DOCTYPE matricula [ ... ]>` y fue implementado en la rama `dtd-interno-matricula` antes de integrarse con `git merge`.

### Pruebas realizadas

| Caso | Predicción | Resultado | Explicación |
|------|------------|-----------|-------------|
| `tipo="familiar"` | Válido | Bien formado y válido | `familiar` pertenece a la enumeración `(familiar|habitual)`. |
| `tipo="habitual"` | Válido | Bien formado y válido | `habitual` pertenece a la enumeración `(familiar|habitual)`. |
| `tipo="temporal"` | Inválido | Bien formado, no válido | `Value "temporal" for attribute tipo of domicilio is not among the enumerated set`. |
| sin `tipo` | Inválido | Bien formado, no válido | `Element domicilio does not carry attribute tipo` (`#REQUIRED`). |

---

## Conclusiones

1. **¿Cuál es la diferencia entre XML bien formado y XML válido?**  
   Un XML bien formado cumple las reglas sintácticas básicas del estándar XML (un único elemento raíz, etiquetas cerradas, anidamiento correcto y atributos entrecomillados). Un XML válido, además de estar bien formado, cumple estrictamente las reglas estructurales y de contenido definidas en un esquema como un DTD.
2. **¿Qué función cumple un DTD?**  
   Define formalmente la gramática de un documento XML: qué elementos existen, su orden, cardinalidad, tipo de contenido (`#PCDATA` o hijos) y qué atributos son obligatorios, opcionales o enumerados.
3. **¿Qué diferencia existe entre DTD interno y externo?**  
   El DTD interno se declara dentro del mismo archivo XML y sirve solo para ese documento; el DTD externo reside en un archivo `.dtd` independiente y puede reutilizarse para validar múltiples documentos XML de manera centralizada.
4. **¿Cómo se expresa cardinalidad en DTD?**  
   Mediante los operadores `?` (cero o uno), `*` (cero o más) y `+` (uno o más), mientras que la ausencia de operador indica exactamente una aparición obligatoria.
5. **¿Cómo puede restringirse un atributo a determinados valores?**  
   Usando una lista enumerada en `<!ATTLIST>`, por ejemplo `<!ATTLIST domicilio tipo (familiar|habitual) #REQUIRED>`, lo que limita el atributo a los valores indicados y lo vuelve obligatorio.
6. **¿Qué ventaja proporcionó Git durante las pruebas?**  
   Permitió modificar documentos XML para ejecutar pruebas negativas de forma controlada sin riesgo de perder la versión válida original y dejando evidencia clara de cada avance mediante commits incrementales.
7. **¿Qué utilidad tuvieron `git diff` y `git restore`?**  
   `git diff` permitió inspeccionar línea por línea los cambios temporales introducidos durante las pruebas negativas, y `git restore` devolvió inmediatamente los archivos a su último estado confirmado y válido.
8. **¿Qué ventaja proporcionó una rama para desarrollar una solución alternativa?**  
   Permitió trabajar la variante con DTD interno (`dtd-interno-matricula`) de forma aislada respecto a la rama principal, probar su validez de forma independiente e integrarla limpiamente mediante `git merge`.
