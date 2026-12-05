# Proyecto Final de POO — Sistema de Inventario para Tienda TCG

Sistema de gestión de inventario y flujo de caja en consola para una **tienda de juegos de cartas coleccionables (TCG)**, desarrollado en **Python 3** bajo el paradigma de **Programación Orientada a Objetos (POO)** y con persistencia automática en archivos `.csv`.

Todo el código fuente reside en [`proyecto-poo.py`](proyecto-poo.py) y está acompañado por la guía de arquitectura [`Resumen del Sistema de Inventario TCG.pdf`](Resumen%20del%20Sistema%20de%20Inventario%20TCG.pdf).

---

## Tabla de Contenidos

1. [Resumen General y Ejecución](#1-resumen-general-y-ejecución)
2. [Librerías Iniciales](#2-librerías-iniciales)
3. [Arquitectura del Sistema (11 Clases en 5 Bloques)](#3-arquitectura-del-sistema-11-clases-en-5-bloques)
4. [Flujo de Ejecución y Menú por Consola](#4-flujo-de-ejecución-y-menú-por-consola)
5. [Reparto para Revisión Oral (Resumen del PDF)](#5-reparto-para-revisión-oral-resumen-del-pdf)
6. [Justificación Técnica del Diseño](#6-justificación-técnica-del-diseño)
   - [6.1 Uso de archivos `.csv` frente a `.txt` plano](#61-uso-de-archivos-csv-frente-a-txt-plano)
   - [6.2 Arquitectura Orientada a Objetos](#62-arquitectura-orientada-a-objetos)
   - [6.3 División de subclases y métodos exclusivos (`desglosar()` y `utilidad()`)](#63-división-de-subclases-y-métodos-exclusivos-desglosar-y-utilidad)
   - [6.4 Manejo de excepciones y validaciones](#64-manejo-de-excepciones-y-validaciones)
   - [6.5 Análisis de los Principios SOLID](#65-análisis-de-los-principios-solid)
7. [Guía Paso a Paso para Capturas de Pantalla de Ejecución](#7-guía-paso-a-paso-para-capturas-de-pantalla-de-ejecución)
8. [Prompt de Referencia Utilizado](#8-prompt-de-referencia-utilizado)

---

## 1. Resumen General y Ejecución

El programa administra el catálogo de productos, compras al proveedor, ventas al cliente, alertas de poco inventario y saldo en caja desde la consola. Toda la información se guarda automáticamente en archivos `.csv` (`productos.csv` y `movimientos.csv`) para conservar los registros al cerrar y volver a abrir el sistema.

Requiere **Python 3** (no necesita dependencias externas; solo utiliza módulos de la biblioteca estándar: `csv`, `abc` y `datetime`).

```bash
python proyecto-poo.py
```

---

## 2. Librerías Iniciales

En las líneas 1 a 3 de `proyecto-poo.py` se importan únicamente tres módulos estándar:

- `import csv`: habilita herramientas para leer y escribir archivos separados por comas (`.csv`), compatibles con hojas de cálculo como Excel.
- `from abc import ABC, abstractmethod`: permite declarar clases abstractas y métodos abstractos obligatorios para las subclases.
- `from datetime import datetime`: consulta el reloj y calendario del sistema para registrar automáticamente la fecha y hora exacta de cada movimiento.

---

## 3. Arquitectura del Sistema (11 Clases en 5 Bloques)

El sistema cuenta con **11 clases** organizadas en **5 bloques** funcionales:

### Bloque 1: Jerarquía de Productos (5 Clases — Herencia y Abstracción)

Agrupa los artículos disponibles en la tienda bajo una superclase común para reutilizar atributos y operaciones básicas de inventario:

- `Producto(ABC)` *(clase padre abstracta)*: concentra los datos compartidos (`nombre`, `costo`, `precio`, `stock`, `stock_seguridad`) y los métodos concretos `comprar()`, `vender()` y `bajo_seguridad()`. Declara dos métodos abstractos (`descripcion()` y `a_fila_csv()`) para obligar a que cada subclase defina su formato en pantalla y su fila en el archivo CSV.
- `Sobre`: hereda de `Producto` y añade `juego` y `cartas_por_sobre`.
- `CajaDeSobres`: hereda de `Producto`, añade `juego` y `sobres_por_caja`, e incorpora el método exclusivo `desglosar()` para abrir cajas selladas y convertirlas en sobres individuales del mismo juego sin afectar el saldo en caja.
- `Mazo`: hereda de `Producto` y añade `juego`, `tipo_mazo` y `cartas_por_mazo`.
- `Extra`: hereda de `Producto` y añade `tipo` (micas, tapetes, carpetas, entre otros accesorios).

### Bloque 2: Jerarquía de Movimientos (3 Clases — Herencia y Polimorfismo)

Registra cada transacción realizada en el sistema y su impacto financiero:

- `Movimiento(ABC)` *(clase padre abstracta)*: almacena `tipo`, `producto`, `cantidad`, `precio_unitario` y `fecha`. Define el cálculo común `total()` y el método abstracto `efecto_en_caja()`.
- `Compra`: representa entradas de mercancía por compras al proveedor. Devuelve el monto en negativo (`-self.total()`) porque constituye un egreso de caja.
- `Venta`: representa salidas de mercancía por ventas al cliente. Devuelve el monto en positivo (`self.total()`) como ingreso a caja e incorpora el método `utilidad()` para calcular la ganancia neta.

### Bloque 3: `GestorArchivos` (Persistencia en CSV y Manejo de Excepciones)

Administra exclusivamente la lectura y escritura en disco mediante dos archivos independientes:

- `productos.csv`: conserva la fotografía vigente del catálogo y sus existencias actuales.
- `movimientos.csv`: conserva el historial cronológico acumulado de todas las compras y ventas.
- **Métodos de archivo**: `guardar_datos()` utiliza `open(..., mode="w", newline="", encoding="utf-8")` para escribir y actualizar la información; `cargar_datos()` utiliza `open(..., mode="r", newline="", encoding="utf-8")` para recuperar los registros al iniciar el programa.
- **Control de errores (`try` / `except`)**: captura `FileNotFoundError` (archivos aún inexistentes), `PermissionError` (archivos bloqueados por otro programa como Excel), `OSError`, `ValueError` e `IndexError` para evitar cierres inesperados.

### Bloque 4: `Inventario` (Lógica de Negocio)

Administra en memoria las listas de `productos` y `movimientos`, evita duplicados en `agregar_producto()`, detecta alertas cuando `stock <= stock_seguridad` (`alertas_stock_bajo()`), calcula el saldo total en caja sumando polimórficamente `efecto_en_caja()` (`saldo()`) y solicita a `GestorArchivos` guardar cada cambio tras registrar compras o ventas.

### Bloque 5: `MenuConsola` (Interfaz de Usuario)

Gestiona la interacción con el usuario mediante `print()` e `input()` (opciones `1` a `7` y `0` para salir), valida entradas numéricas con `try / except ValueError` (`leer_entero()` y `leer_flotante()`), valida textos no vacíos (`leer_texto()`) y delega las operaciones de negocio al `Inventario`.

---

## 4. Flujo de Ejecución y Menú por Consola

En el bloque principal (`if __name__ == "__main__":`):

```python
if __name__ == "__main__":
    gestor = GestorArchivos()
    inventario = Inventario(gestor)
    gestor.cargar_datos(inventario)
    menu = MenuConsola(inventario)
    menu.ejecutar()
```

El programa crea las instancias de `GestorArchivos` e `Inventario`, ejecuta `gestor.cargar_datos(inventario)` para restaurar los datos previos desde CSV y mantiene activo `menu.ejecutar()` mediante una bandera booleana (`salir = False`) hasta seleccionar la opción `0`.

### Opciones del Menú

1. **Ver reporte de inventario:** lista todos los productos con su descripción, costo, precio, stock actual, margen de seguridad, etiqueta `[STOCK BAJO]` si aplica, total de movimientos y saldo en caja.
2. **Registrar compra al proveedor:** aumenta el stock del producto elegido, registra un movimiento `Compra` (egreso de caja) y guarda en CSV.
3. **Registrar venta al cliente:** descuenta stock (validando existencias), registra una `Venta` (ingreso a caja), muestra la utilidad obtenida, avisa si el producto quedó en o por debajo de su stock de seguridad y guarda en CSV.
4. **Ver alertas de stock bajo:** muestra únicamente los productos cuyo stock es menor o igual a su margen de seguridad.
5. **Desglosar caja en sobres:** descuenta cajas de `CajaDeSobres`, suma los sobres correspondientes al `Sobre` compatible del mismo juego y guarda en CSV sin generar movimiento monetario.
6. **Ver historial de movimientos y saldo:** muestra cada compra y venta con su fecha, producto, cantidad, efecto en caja y el saldo total acumulado.
7. **Registrar nuevo producto:** permite dar de alta un `Sobre`, `CajaDeSobres`, `Mazo` o `Extra`, validando entradas y guardando en `productos.csv`.
0. **Salir:** guarda los datos en disco y finaliza el programa.

---

## 5. Reparto para Revisión Oral (Resumen del PDF)

De acuerdo con [`Resumen del Sistema de Inventario TCG.pdf`](Resumen%20del%20Sistema%20de%20Inventario%20TCG.pdf), la defensa oral del proyecto se organiza en tres bloques:

| Integrante | Bloque asignado | Clases y conceptos clave a defender |
| :--- | :--- | :--- |
| **Integrante 1** | Jerarquía de Productos | `Producto(ABC)`, `Sobre`, `CajaDeSobres`, `Mazo`, `Extra`. Herencia, abstracción (`@abstractmethod`) y método específico `desglosar()`. |
| **Integrante 2** | Movimientos y Archivos | `Movimiento(ABC)`, `Compra`, `Venta` y `GestorArchivos`. Polimorfismo (`efecto_en_caja()`), modos `"w"` / `"r"` y excepciones. |
| **Integrante 3** | Negocio e Interfaz | `Inventario`, `MenuConsola` y bloque `__main__`. Separación de responsabilidades (SOLID), alertas de stock y validación de entradas. |

> **Nota para la exposición:** Cada clase tiene una responsabilidad bien delimitada (SRP). Si se requiere agregar un nuevo tipo de artículo en el futuro, basta con crear una nueva subclase de `Producto` e implementar sus dos métodos abstractos sin modificar la lógica de `Inventario` ni de `GestorArchivos`.

---

## 6. Justificación Técnica del Diseño

### 6.1 Uso de archivos `.csv` frente a `.txt` plano

Para la persistencia de `productos.csv` y `movimientos.csv` se eligió el formato **CSV (Comma-Separated Values)** mediante la librería estándar `csv` de Python, en lugar de archivos `.txt` planos con separadores manuales, por las siguientes razones técnicas:

1. **Estructura tabular nativa:** Los datos del inventario y del historial de transacciones tienen un esquema fijo de filas y columnas (encabezados como `categoria,nombre,costo,precio,stock,stock_seguridad,juego,cantidad_extra,subtipo`). El formato CSV representa tablas de manera directa y estandarizada.
2. **Prevención de errores de parseo:** Un `.txt` plano obliga a dividir líneas manualmente con `.split("|")` o `.split(",")`, lo cual falla si el nombre de un producto contiene el carácter separador o comillas. `csv.writer` y `csv.reader` gestionan automáticamente el escape de caracteres especiales y saltos de línea (`newline=""`, `encoding="utf-8"`).
3. **Auditoría directa en hojas de cálculo:** Los archivos `.csv` pueden abrirse directamente en Microsoft Excel, LibreOffice Calc o Google Sheets para revisar precios, existencias y movimientos históricos sin necesidad de herramientas externas.

```python
with open(self.archivo_productos, mode="w", newline="", encoding="utf-8") as archivo:
    escritor = csv.writer(archivo)
    escritor.writerow([
        "categoria", "nombre", "costo", "precio", "stock",
        "stock_seguridad", "juego", "cantidad_extra", "subtipo"
    ])
    for p in productos:
        escritor.writerow(p.a_fila_csv())
```

---

### 6.2 Arquitectura Orientada a Objetos

El diseño de 11 clases aplica los pilares fundamentales de la POO:

- **Abstracción y Clases Abstractas (`abc.ABC`):** `Producto` y `Movimiento` actúan como contratos base que no pueden instanciarse directamente. Obligan a todas sus subclases a implementar los métodos decorados con `@abstractmethod`:
  - En `Producto`: `descripcion()` y `a_fila_csv()`.
  - En `Movimiento`: `efecto_en_caja()`.

```python
class Producto(ABC):
    """Clase abstracta base para todos los productos de la tienda TCG."""
    ...
    @abstractmethod
    def descripcion(self):
        pass

    @abstractmethod
    def a_fila_csv(self):
        pass
```

- **Herencia y Sobreescritura / Polimorfismo:**
  - Las cuatro subclases de producto (`Sobre`, `CajaDeSobres`, `Mazo`, `Extra`) reutilizan `comprar()`, `vender()` y `bajo_seguridad()` definidos en `Producto`, pero sobreescriben `descripcion()` y `a_fila_csv()` según sus atributos específicos.
  - `Compra` y `Venta` heredan `total()` de `Movimiento` y sobreescriben `efecto_en_caja()` de manera polimórfica: `Compra` retorna `-self.total()` (egreso) y `Venta` retorna `self.total()` (ingreso). Gracias a esto, `Inventario.saldo()` suma todos los movimientos sin preguntar de qué tipo es cada uno:

```python
def saldo(self):
    total_caja = 0
    for m in self.movimientos:
        total_caja = total_caja + m.efecto_en_caja()
    return total_caja
```

- **Composición e Inyección de Dependencias:**
  - `Inventario` **compone** listas de objetos `Producto` y `Movimiento`, y recibe un `GestorArchivos` por constructor (`Inventario(gestor_archivos)`).
  - `MenuConsola` recibe la instancia de `Inventario` por constructor (`MenuConsola(inventario)`).
  - El ensamblaje completo se realiza en el punto de entrada `__main__`, desacoplando la creación de dependencias de su uso interno.

---

### 6.3 División de subclases y métodos exclusivos (`desglosar()` y `utilidad()`)

La división en subclases responde a que cada categoría de producto TCG y cada tipo de movimiento posee atributos y reglas de negocio propias que no tendrían sentido en una única clase genérica llena de campos nulos:

- **`Sobre` (`juego`, `cartas_por_sobre`):** representa la unidad mínima de venta al detalle.
- **`CajaDeSobres` (`juego`, `sobres_por_caja`):** representa cajas selladas que pueden venderse completas o abrirse para surtir sobres individuales. Para ello implementa el **método exclusivo `desglosar(sobre, n)`**:
  - Valida que `n > 0`, que la caja y el sobre pertenezcan al mismo `juego` y que exista stock suficiente de cajas (`self.vender(n)`).
  - Suma `n * self.sobres_por_caja` al stock del `Sobre` mediante `sobre.comprar(...)`.
  - Desde `MenuConsola.opcion_desglosar()`, actualiza los CSV sin crear un registro en `movimientos.csv` ni alterar el saldo en caja, ya que es una conversión interna de mercancía y no una compra ni una venta.

```python
def desglosar(self, sobre, n):
    """Convierte n cajas en (n * sobres_por_caja) sobres individuales."""
    if n <= 0:
        print("Error: la cantidad de cajas a desglosar debe ser mayor a cero.")
        return False
    if self.juego != sobre.juego:
        print(f"Error: no se puede desglosar '{self.nombre}' ({self.juego}) en '{sobre.nombre}' ({sobre.juego}).")
        return False
    if not self.vender(n):
        return False
    sobre.comprar(n * self.sobres_por_caja)
    return True
```

- **`Mazo` (`juego`, `tipo_mazo`, `cartas_por_mazo`):** distingue productos preconstruidos (Starter Deck, Commander, etc.).
- **`Extra` (`tipo`):** modela accesorios (micas, carpetas, tapetes) que no pertenecen a un juego TCG específico.
- **`Venta.utilidad()`:** es un método exclusivo de `Venta` (no tiene sentido en `Compra`) que calcula la ganancia neta de la operación restando el costo unitario histórico al precio de venta unitario multiplicado por la cantidad vendida:

```python
def utilidad(self):
    return (self.precio_unitario - self.costo_unitario) * self.cantidad
```

---

### 6.4 Manejo de excepciones y validaciones

El proyecto protege la estabilidad de la ejecución en tres capas:

1. **Capa de Persistencia (`GestorArchivos`):**
   - `FileNotFoundError`: en `cargar_datos()`, si `productos.csv` o `movimientos.csv` aún no existen, muestra un aviso informativo y permite continuar con el inventario vacío hasta que se guarden datos.
   - `PermissionError`: tanto en `guardar_datos()` como en `cargar_datos()`, evita que el programa colapse si el archivo está bloqueado por otro proceso (por ejemplo, abierto en Excel).
   - `OSError`: captura fallos generales de entrada/salida en disco.
   - `(ValueError, IndexError)`: dentro del bucle de lectura por fila, protege contra líneas corruptas o mal formateadas en el CSV sin detener la carga del resto de registros.

```python
except PermissionError:
    print("Error de permisos: cierra los archivos CSV si están abiertos en Excel.")
except OSError as error:
    print(f"Error al guardar archivos: {error}")
```

2. **Capa de Interfaz (`MenuConsola`):**
   - `leer_entero()` y `leer_flotante()` envuelven `int(input(...))` y `float(input(...))` en bloques `try / except ValueError`, devolviendo `None` e informando al usuario si ingresa texto en lugar de números.
   - `leer_texto()` verifica que la cadena no quede vacía.

```python
def leer_entero(self, mensaje):
    try:
        return int(input(mensaje))
    except ValueError:
        print("Error: debes ingresar un número entero válido.")
        return None
```

3. **Capa de Modelo y Reglas de Negocio (`Producto` y subclases):**
   - En los constructores (`__init__`), las validaciones mediante condicionales `if` impiden almacenar costos, precios, stock o márgenes negativos, mostrando un aviso y asignando valores seguros por defecto.
   - En `comprar()`, `vender()` y `desglosar()`, las cantidades menores o iguales a cero o las ventas que superan el stock disponible muestran un mensaje de error y retornan `False`, impidiendo que `Inventario` registre movimientos inválidos o stock negativo.

---

### 6.5 Análisis de los Principios SOLID

1. **S — Principio de Responsabilidad Única (SRP):**
   Cada clase tiene una única razón para cambiar: `GestorArchivos` solo lee/escribe CSV; `Inventario` solo gestiona la lógica de negocio en memoria; `MenuConsola` solo interactúa con el usuario por consola; y cada `Producto` / `Movimiento` modela su entidad.
   ```python
   class GestorArchivos:
       """Se encarga únicamente de guardar y cargar datos en archivos CSV."""
   ```

2. **O — Principio Abierto/Cerrado (OCP):**
   El sistema está abierto a la extensión (se pueden agregar nuevas subclases de `Producto` o `Movimiento`) sin modificar la lógica de cálculo de `Inventario.saldo()` ni `Inventario.reporte()`.
   ```python
   for p in self.productos:
       ...
       print(f"{i + 1}. {p.descripcion()} | ...")
   ```

3. **L — Principio de Sustitución de Liskov (LSP):**
   Cualquier subclase (`Sobre`, `CajaDeSobres`, `Mazo`, `Extra`) puede sustituir a `Producto`, y cualquier `Compra` o `Venta` puede sustituir a `Movimiento` en listas y métodos sin romper el comportamiento esperado.
   ```python
   def efecto_en_caja(self):
       return -self.total()  # Compra

   def efecto_en_caja(self):
       return self.total()   # Venta
   ```

4. **I — Principio de Segregación de Interfaces (ISP):**
   Las clases base abstractas definen únicamente los contratos mínimos indispensables (`descripcion()` y `a_fila_csv()` en `Producto`; `efecto_en_caja()` en `Movimiento`). Métodos especializados como `desglosar()` o `utilidad()` viven solo en las subclases que realmente los necesitan (`CajaDeSobres` y `Venta`), evitando obligar a otras clases a implementarlos.
   ```python
   class Venta(Movimiento):
       ...
       def utilidad(self):
           return (self.precio_unitario - self.costo_unitario) * self.cantidad
   ```

5. **D — Principio de Inversión de Dependencias (DIP):**
   Las clases de alto nivel operan sobre abstracciones (`Producto`, `Movimiento`) y reciben sus colaboradores por inyección de dependencias en lugar de acoplarse internamente a su creación:
   ```python
   if __name__ == "__main__":
       gestor = GestorArchivos()
       inventario = Inventario(gestor)
       gestor.cargar_datos(inventario)
       menu = MenuConsola(inventario)
       menu.ejecutar()
   ```

---

## 7. Guía Paso a Paso para Capturas de Pantalla de Ejecución

Sigue este orden exacto para generar todas las evidencias de ejecución sin dañar tus datos reales:

1. **Captura 1 — Arranque inicial limpio (`FileNotFoundError` controlado):**
   - Asegúrate de que no existan `productos.csv` ni `movimientos.csv` en la carpeta (o muévelos temporalmente a otra carpeta).
   - Ejecuta `python proyecto-poo.py`.
   - Toma captura donde se muestren los avisos:
     `Aviso: 'productos.csv' no existe aún. Se creará al guardar.`
     `Aviso: 'movimientos.csv' no existe aún. Se creará al guardar.`
     y el menú principal desplegado sin errores.

2. **Captura 2 — Registro de los 4 tipos de productos (Opción `7`):**
   - Elige `7` y registra un **Sobre** (ej. *Sobre Pokémon 151*, costo `80`, precio `120`, stock `20`, stock mínimo `10`, juego `Pokémon`, `10` cartas/sobre).
   - Elige `7` y registra una **CajaDeSobres** del mismo juego (ej. *Caja Pokémon 151*, costo `2500`, precio `3600`, stock `3`, stock mínimo `1`, juego `Pokémon`, `36` sobres/caja).
   - Elige `7` y registra un **Mazo** (ej. *Mazo Commander Eldrazi*, costo `700`, precio `1100`, stock `4`, stock mínimo `2`, juego `Magic`, tipo `Commander`, `100` cartas).
   - Elige `7` y registra un **Extra** (ej. *Micas Dragon Shield*, costo `150`, precio `260`, stock `10`, stock mínimo `5`, tipo `micas`).
   - Toma captura de los mensajes de confirmación `"Producto registrado y guardado con éxito: ..."`.

3. **Captura 3 — Reporte de inventario inicial (Opción `1`):**
   - Elige `1` para mostrar los 4 productos registrados con su descripción polimórfica, costos, precios y stock.

4. **Captura 4 — Compra al proveedor (Opción `2`):**
   - Elige `2`, selecciona el *Mazo Commander Eldrazi* e ingresa una cantidad (ej. `2`).
   - Captura el mensaje de egreso de caja y nuevo stock.

5. **Captura 5 — Venta al cliente y alerta de stock bajo (Opción `3`):**
   - Elige `3`, selecciona *Micas Dragon Shield* y vende `6` unidades (quedará en `4`, por debajo del mínimo `5`).
   - Captura el ingreso a caja, la **utilidad** calculada y el mensaje `ALERTA: 'Micas Dragon Shield' quedó en o por debajo del margen de seguridad`.

6. **Captura 6 — Consulta de alertas de stock bajo (Opción `4`):**
   - Elige `4` y captura la lista de alertas mostrando *Micas Dragon Shield*.

7. **Captura 7 — Desglose de caja en sobres (Opción `5`):**
   - Elige `5`, selecciona *Caja Pokémon 151* y desglosa `1` caja.
   - Captura el mensaje `Desglose exitoso: -1 'Caja Pokémon 151' -> +36 'Sobre Pokémon 151'.`
   - Luego elige `1` o `6` para evidenciar que el stock cambió pero el saldo en caja no se alteró por el desglose.

8. **Captura 8 — Historial de movimientos y saldo en caja (Opción `6`):**
   - Elige `6` y captura la tabla de movimientos con fechas, `COMPRA`, `VENTA`, su `Efecto en caja` (negativo y positivo) y el `Saldo total en caja`.

9. **Captura 9 — Manejo de excepciones en consola (`ValueError` por texto en lugar de número):**
   - En el menú, elige `2` (o `3`), selecciona un producto y cuando pida la cantidad escribe letras (ej. `abc`).
   - Captura el mensaje `Error: debes ingresar un número entero válido.` sin que el programa se cierre.

10. **Captura 10 — Validación de reglas de negocio (vender o desglosar más del stock disponible):**
    - Elige `3` (Venta) o `5` (Desglosar), selecciona un producto e ingresa una cantidad mayor a su stock actual (ej. `999`).
    - Captura el mensaje `Error: stock insuficiente para '...'`.

11. **Captura 11 — Captura de `PermissionError` con Excel:**
    - Abre `productos.csv` en **Microsoft Excel** (Excel bloquea el archivo para escritura mientras está abierto).
    - Sin cerrar Excel, regresa a la consola del programa e intenta guardar (por ejemplo, elige `0` para salir o realiza una operación).
    - Captura el mensaje `Error de permisos: cierra los archivos CSV si están abiertos en Excel.` demostrando que el sistema no colapsa.

12. **Captura 12 — Persistencia tras reiniciar:**
    - Cierra Excel, sal con `0` (o vuelve a ejecutar `python proyecto-poo.py`) y muestra que al iniciar carga automáticamente los productos y movimientos guardados (`Se cargaron X productos.` / `Se cargaron Y movimientos.`).

---

## 8. Prompt de Referencia Utilizado

> *"Actúa como un experto en Programación Orientada a Objetos (POO) en Python y arquitectura de software. Te adjunto el código completo de mi proyecto (un sistema de inventario en consola para una tienda de cartas coleccionables TCG) junto con las instrucciones y rúbrica de la tarea de mi materia..."*
>
> Este `README.md` consolida la justificación técnica completa (uso de `.csv` frente a `.txt`, arquitectura de 11 clases, subclases y métodos exclusivos `desglosar()` y `utilidad()`, manejo de excepciones y análisis de los 5 principios SOLID con fragmentos reales de `proyecto-poo.py`), el resumen de [`Resumen del Sistema de Inventario TCG.pdf`](Resumen%20del%20Sistema%20de%20Inventario%20TCG.pdf) y la guía paso a paso para las capturas de pantalla de ejecución.

## 10 hola