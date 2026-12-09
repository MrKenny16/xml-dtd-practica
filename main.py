from pathlib import Path
from lxml import etree


BASE_DIR = Path(__file__).resolve().parent

DOCUMENTOS = {
    "1": ("ejercicio1/pedido.xml", None),
    "2": ("ejercicio2/nota.xml", "ejercicio2/nota.dtd"),
    "3": ("ejercicio2/nota-interno.xml", "INTERNO"),
    "4": ("ejercicio3/matricula.xml", "ejercicio3/matricula.dtd"),
    "5": ("ejercicio3/matricula-interno.xml", "INTERNO"),
}

ARCHIVOS_VER = [
    "ejercicio1/pedido.xml",
    "ejercicio2/nota.xml",
    "ejercicio2/nota.dtd",
    "ejercicio2/nota-interno.xml",
    "ejercicio3/matricula.xml",
    "ejercicio3/matricula.dtd",
    "ejercicio3/matricula-interno.xml",
]


def validar_xml_bytes(contenido_bytes, modo_dtd=None, base_url=None):
    try:
        doc = etree.fromstring(contenido_bytes, etree.XMLParser(dtd_validation=False))
    except etree.XMLSyntaxError as err:
        return False, False, f"Error de sintaxis XML: {err}"

    if modo_dtd is None:
        return True, None, "Documento bien formado (sin DTD asociado)."

    if modo_dtd == "INTERNO":
        try:
            etree.fromstring(contenido_bytes, etree.XMLParser(dtd_validation=True))
            return True, True, "Documento bien formado y válido según su DTD interno."
        except etree.XMLSyntaxError as err:
            return True, False, f"No válido según DTD interno: {err}"

    dtd_ruta = Path(modo_dtd)
    if not dtd_ruta.is_absolute():
        dtd_ruta = BASE_DIR / dtd_ruta
    if not dtd_ruta.exists():
        return True, False, f"No se encontró el archivo DTD: {dtd_ruta}"

    try:
        with open(dtd_ruta, "rb") as f:
            dtd = etree.DTD(f)
        if dtd.validate(doc):
            return True, True, f"Documento bien formado y válido según {dtd_ruta.name}."
        return True, False, f"No válido según {dtd_ruta.name}: {dtd.error_log.last_error}"
    except Exception as err:
        return True, False, f"Error al validar con DTD: {err}"


def validar_archivo(ruta_relativa, modo_dtd=None):
    ruta = BASE_DIR / ruta_relativa
    if not ruta.exists():
        return False, False, f"Archivo no encontrado: {ruta}"
    return validar_xml_bytes(ruta.read_bytes(), modo_dtd, str(ruta))


def imprimir_resultado(nombre, bien_formado, valido, detalle):
    estado_bf = "Sí" if bien_formado else "No"
    if valido is None:
        estado_val = "N/A (solo buena formación)"
    else:
        estado_val = "Sí" if valido else "No"
    print(f"\nArchivo: {nombre}")
    print(f"  Bien formado : {estado_bf}")
    print(f"  Válido DTD   : {estado_val}")
    print(f"  Detalle      : {detalle}")


def opcion_validar_todos():
    print("\n--- Validación de todos los documentos ---")
    for ruta_rel, modo_dtd in DOCUMENTOS.values():
        bf, val, det = validar_archivo(ruta_rel, modo_dtd)
        imprimir_resultado(ruta_rel, bf, val, det)


def opcion_inspeccionar():
    print("\n--- Archivos disponibles ---")
    for idx, ruta_rel in enumerate(ARCHIVOS_VER, start=1):
        print(f"  {idx}. {ruta_rel}")
    eleccion = input("Seleccione el número de archivo (Enter para volver): ").strip()
    if not eleccion.isdigit():
        return
    pos = int(eleccion) - 1
    if pos < 0 or pos >= len(ARCHIVOS_VER):
        print("Opción fuera de rango.")
        return

    ruta_rel = ARCHIVOS_VER[pos]
    ruta = BASE_DIR / ruta_rel
    print(f"\n--- Contenido de {ruta_rel} ---")
    print(ruta.read_text(encoding="utf-8"))

    if ruta_rel.endswith(".xml"):
        modo = None
        for r, m in DOCUMENTOS.values():
            if r == ruta_rel:
                modo = m
                break
        bf, val, det = validar_archivo(ruta_rel, modo)
        imprimir_resultado(ruta_rel, bf, val, det)


def obtener_pruebas_negativas():
    nota_orig = (BASE_DIR / "ejercicio2/nota.xml").read_text(encoding="utf-8")
    mat_orig = (BASE_DIR / "ejercicio3/matricula.xml").read_text(encoding="utf-8")
    return [
        (
            "Nota: sustituir <para> por <destinatario>",
            nota_orig.replace("<para>Elena</para>", "<destinatario>Elena</destinatario>"),
            "ejercicio2/nota.dtd",
        ),
        (
            "Nota: intercambiar orden de <para> y <de>",
            nota_orig.replace(
                "<para>Elena</para>\n  <de>Carlos</de>",
                "<de>Carlos</de>\n  <para>Elena</para>",
            ),
            "ejercicio2/nota.dtd",
        ),
        (
            "Nota: agregar <telefono>5551234567</telefono>",
            nota_orig.replace("</nota>", "  <telefono>5551234567</telefono>\n</nota>"),
            "ejercicio2/nota.dtd",
        ),
        (
            "Matrícula: eliminar todos los domicilios (cardinalidad +)",
            mat_orig.replace(
                '<domicilio tipo="familiar">Calle Hidalgo 120, Col. Centro</domicilio>\n      <domicilio tipo="habitual">Avenida Reforma 45, Depto. 4</domicilio>',
                "",
            ),
            "ejercicio3/matricula.dtd",
        ),
        (
            'Matrícula: atributo tipo="temporal" fuera de enumeración',
            mat_orig.replace('tipo="familiar"', 'tipo="temporal"'),
            "ejercicio3/matricula.dtd",
        ),
        (
            "Matrícula: omitir atributo obligatorio tipo",
            mat_orig.replace(' tipo="familiar"', ""),
            "ejercicio3/matricula.dtd",
        ),
    ]


def opcion_pruebas_negativas():
    pruebas = obtener_pruebas_negativas()
    print("\n--- Pruebas negativas (en memoria, sin alterar archivos) ---")
    for idx, (titulo, _, _) in enumerate(pruebas, start=1):
        print(f"  {idx}. {titulo}")
    print("  7. Ejecutar todas las pruebas negativas")
    eleccion = input("Seleccione una opción (Enter para volver): ").strip()
    if not eleccion.isdigit():
        return
    num = int(eleccion)
    if num == 7:
        for titulo, xml_txt, dtd_rel in pruebas:
            bf, val, det = validar_xml_bytes(xml_txt.encode("utf-8"), dtd_rel)
            imprimir_resultado(titulo, bf, val, det)
        return
    if 1 <= num <= len(pruebas):
        titulo, xml_txt, dtd_rel = pruebas[num - 1]
        print(f"\n--- XML de prueba ({titulo}) ---\n{xml_txt}")
        bf, val, det = validar_xml_bytes(xml_txt.encode("utf-8"), dtd_rel)
        imprimir_resultado(titulo, bf, val, det)
    else:
        print("Opción fuera de rango.")


def construir_elemento_texto(padre, etiqueta, texto):
    el = etree.SubElement(padre, etiqueta)
    el.text = texto
    return el


def crear_pedido_interactivo():
    id_pedido = input("ID del pedido (ej. PED-002): ").strip() or "PED-002"
    destinatario = input("Destinatario: ").strip() or "Cliente"
    articulo = input("Artículo: ").strip() or "Producto"
    cantidad = input("Cantidad: ").strip() or "1"
    calle = input("Calle: ").strip() or "Calle Principal"
    numero = input("Número: ").strip() or "1"
    piso = input("Piso: ").strip() or "PB"
    letra = input("Letra: ").strip() or "A"
    fecha = input("Fecha de entrega (YYYY-MM-DD): ").strip() or "2026-12-20"

    raiz = etree.Element("pedido", id=id_pedido)
    construir_elemento_texto(raiz, "destinatario", destinatario)
    art = construir_elemento_texto(raiz, "articulo", articulo)
    art.set("cantidad", cantidad)
    dir_el = etree.SubElement(raiz, "direccion")
    construir_elemento_texto(dir_el, "calle", calle)
    construir_elemento_texto(dir_el, "numero", numero)
    construir_elemento_texto(dir_el, "piso", piso)
    construir_elemento_texto(dir_el, "letra", letra)
    construir_elemento_texto(raiz, "fecha_entrega", fecha)
    return etree.tostring(raiz, pretty_print=True, xml_declaration=True, encoding="UTF-8"), None


def crear_nota_interactiva():
    para = input("Para: ").strip() or "Destinatario"
    de = input("De: ").strip() or "Remitente"
    titulo = input("Título: ").strip() or "Aviso"
    contenido = input("Contenido: ").strip() or "Mensaje de prueba"

    raiz = etree.Element("nota")
    construir_elemento_texto(raiz, "para", para)
    construir_elemento_texto(raiz, "de", de)
    construir_elemento_texto(raiz, "titulo", titulo)
    construir_elemento_texto(raiz, "contenido", contenido)
    return etree.tostring(
        raiz,
        pretty_print=True,
        xml_declaration=True,
        encoding="UTF-8",
        doctype='<!DOCTYPE nota SYSTEM "nota.dtd">',
    ), "ejercicio2/nota.dtd"


def crear_matricula_interactiva():
    dni = input("DNI: ").strip() or "00000000X"
    nombre = input("Nombre completo: ").strip() or "Estudiante"
    titulacion = input("Titulación: ").strip() or "Ingeniería"
    curso = input("Curso académico: ").strip() or "2026-2027"
    domicilios = []
    while True:
        tipo = input("Tipo de domicilio (familiar / habitual): ").strip()
        direccion = input("Dirección del domicilio: ").strip() or "Calle Sin Nombre 1"
        domicilios.append((tipo, direccion))
        mas = input("¿Agregar otro domicilio? (s/n): ").strip().lower()
        if mas != "s":
            break
    tipo_mat = input("Tipo de matrícula (Ordinaria / Beca): ").strip() or "Ordinaria"

    raiz = etree.Element("matricula")
    personal = etree.SubElement(raiz, "personal")
    construir_elemento_texto(personal, "dni", dni)
    construir_elemento_texto(personal, "nombre", nombre)
    construir_elemento_texto(personal, "titulacion", titulacion)
    construir_elemento_texto(personal, "curso_academico", curso)
    doms_el = etree.SubElement(personal, "domicilios")
    for tipo, direccion in domicilios:
        dom_el = construir_elemento_texto(doms_el, "domicilio", direccion)
        if tipo:
            dom_el.set("tipo", tipo)
    pago = etree.SubElement(raiz, "pago")
    construir_elemento_texto(pago, "tipo_matricula", tipo_mat)

    return etree.tostring(
        raiz,
        pretty_print=True,
        xml_declaration=True,
        encoding="UTF-8",
        doctype='<!DOCTYPE matricula SYSTEM "matricula.dtd">',
    ), "ejercicio3/matricula.dtd"


def opcion_crear_y_validar():
    print("\n--- Generar y validar XML interactivamente ---")
    print("  1. Nuevo Pedido (Ejercicio 1)")
    print("  2. Nueva Nota (Ejercicio 2)")
    print("  3. Nueva Matrícula (Ejercicio 3)")
    eleccion = input("Seleccione tipo (Enter para volver): ").strip()
    constructores = {
        "1": crear_pedido_interactivo,
        "2": crear_nota_interactiva,
        "3": crear_matricula_interactiva,
    }
    if eleccion not in constructores:
        return

    xml_bytes, dtd_rel = constructores[eleccion]()
    print("\n--- XML generado ---")
    print(xml_bytes.decode("utf-8"))
    bf, val, det = validar_xml_bytes(xml_bytes, dtd_rel)
    imprimir_resultado("Documento generado", bf, val, det)

    guardar = input("\n¿Desea guardar este XML en un archivo? (s/n): ").strip().lower()
    if guardar == "s":
        destino = input("Ruta del archivo (relativa al proyecto o absoluta): ").strip()
        if destino:
            ruta_out = Path(destino)
            if not ruta_out.is_absolute():
                ruta_out = BASE_DIR / ruta_out
            ruta_out.parent.mkdir(parents=True, exist_ok=True)
            ruta_out.write_bytes(xml_bytes)
            print(f"Archivo guardado en: {ruta_out}")


def opcion_validar_externo():
    print("\n--- Validar un archivo XML personalizado ---")
    ruta_xml = input("Ruta del archivo XML: ").strip()
    if not ruta_xml:
        return
    p_xml = Path(ruta_xml)
    if not p_xml.is_absolute():
        p_xml = BASE_DIR / p_xml
    if not p_xml.exists():
        print(f"No existe el archivo: {p_xml}")
        return

    modo = input("DTD: ingrese ruta de .dtd, 'INTERNO' o Enter para solo buena formación: ").strip()
    if not modo:
        modo_dtd = None
    elif modo.upper() == "INTERNO":
        modo_dtd = "INTERNO"
    else:
        modo_dtd = modo

    bf, val, det = validar_xml_bytes(p_xml.read_bytes(), modo_dtd, str(p_xml))
    imprimir_resultado(str(p_xml), bf, val, det)


def mostrar_menu():
    print("\n==========================================")
    print("  Práctica XML, DTD y Git - Menú Interactivo")
    print("==========================================")
    print("  1. Validar todos los documentos de la práctica")
    print("  2. Inspeccionar y validar un archivo específico")
    print("  3. Ejecutar pruebas negativas interactivas")
    print("  4. Crear y validar un nuevo XML interactivamente")
    print("  5. Validar un archivo XML personalizado por ruta")
    print("  0. Salir")


def main():
    acciones = {
        "1": opcion_validar_todos,
        "2": opcion_inspeccionar,
        "3": opcion_pruebas_negativas,
        "4": opcion_crear_y_validar,
        "5": opcion_validar_externo,
    }
    while True:
        mostrar_menu()
        opcion = input("Elija una opción: ").strip()
        if opcion == "0":
            print("Saliendo del programa.")
            break
        accion = acciones.get(opcion)
        if accion:
            accion()
        else:
            print("Opción no válida. Intente de nuevo.")


if __name__ == "__main__":
    main()
