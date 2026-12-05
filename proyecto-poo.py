import csv
from abc import ABC, abstractmethod
from datetime import datetime


# ==========================================
# JERARQUÍA DE PRODUCTOS
# ==========================================

class Producto(ABC):
    """Clase abstracta base para todos los productos de la tienda TCG."""

    def __init__(self, nombre, costo, precio, stock=0, stock_seguridad=5):
        self.nombre = nombre

        if costo < 0:
            print(f"Aviso: costo negativo en '{nombre}'. Se asigna 0.")
            costo = 0
        if precio < 0:
            print(f"Aviso: precio negativo en '{nombre}'. Se asigna 0.")
            precio = 0
        if stock < 0:
            print(f"Aviso: stock negativo en '{nombre}'. Se asigna 0.")
            stock = 0
        if stock_seguridad < 0:
            print(f"Aviso: stock de seguridad negativo en '{nombre}'. Se asigna 5.")
            stock_seguridad = 5

        self.costo = costo
        self.precio = precio
        self.stock = stock
        self.stock_seguridad = stock_seguridad

    def comprar(self, cantidad):
        if cantidad <= 0:
            print("Error: la cantidad a comprar debe ser mayor a cero.")
            return False
        self.stock = self.stock + cantidad
        return True

    def vender(self, cantidad):
        if cantidad <= 0:
            print("Error: la cantidad a vender debe ser mayor a cero.")
            return False
        if cantidad > self.stock:
            print(f"Error: stock insuficiente para '{self.nombre}'. Disponible: {self.stock}.")
            return False
        self.stock = self.stock - cantidad
        return True

    def bajo_seguridad(self):
        return self.stock <= self.stock_seguridad

    @abstractmethod
    def descripcion(self):
        pass

    @abstractmethod
    def a_fila_csv(self):
        pass


class Sobre(Producto):
    """Sobre individual de cartas coleccionables."""

    def __init__(self, nombre, costo, precio, juego, cartas_por_sobre, stock=0, stock_seguridad=10):
        super().__init__(nombre, costo, precio, stock, stock_seguridad)
        self.juego = juego
        if cartas_por_sobre <= 0:
            print(f"Aviso: cartas por sobre inválidas en '{nombre}'. Se asigna 10.")
            cartas_por_sobre = 10
        self.cartas_por_sobre = cartas_por_sobre

    def descripcion(self):
        return f"Sobre [{self.juego}] - {self.nombre} ({self.cartas_por_sobre} cartas/sobre)"

    def a_fila_csv(self):
        return ["Sobre", self.nombre, self.costo, self.precio, self.stock,
                self.stock_seguridad, self.juego, self.cartas_por_sobre, ""]


class CajaDeSobres(Producto):
    """Caja sellada que contiene múltiples sobres."""

    def __init__(self, nombre, costo, precio, juego, sobres_por_caja, stock=0, stock_seguridad=2):
        super().__init__(nombre, costo, precio, stock, stock_seguridad)
        self.juego = juego
        if sobres_por_caja <= 0:
            print(f"Aviso: sobres por caja inválidos en '{nombre}'. Se asigna 12.")
            sobres_por_caja = 12
        self.sobres_por_caja = sobres_por_caja

    def descripcion(self):
        return f"Caja de sobres [{self.juego}] - {self.nombre} ({self.sobres_por_caja} sobres/caja)"

    def a_fila_csv(self):
        return ["CajaDeSobres", self.nombre, self.costo, self.precio, self.stock,
                self.stock_seguridad, self.juego, self.sobres_por_caja, ""]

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


class Mazo(Producto):
    """Mazo preconstruido (Starter Deck / Structure Deck)."""

    def __init__(self, nombre, costo, precio, juego, tipo_mazo, cartas_por_mazo, stock=0, stock_seguridad=3):
        super().__init__(nombre, costo, precio, stock, stock_seguridad)
        self.juego = juego
        if tipo_mazo == "":
            print(f"Aviso: tipo de mazo vacío en '{nombre}'. Se asigna 'Starter Deck'.")
            tipo_mazo = "Starter Deck"
        if cartas_por_mazo <= 0:
            print(f"Aviso: cartas por mazo inválidas en '{nombre}'. Se asigna 60.")
            cartas_por_mazo = 60
        self.tipo_mazo = tipo_mazo
        self.cartas_por_mazo = cartas_por_mazo

    def descripcion(self):
        return f"Mazo [{self.juego}] - {self.nombre} ({self.tipo_mazo}, {self.cartas_por_mazo} cartas)"

    def a_fila_csv(self):
        return ["Mazo", self.nombre, self.costo, self.precio, self.stock,
                self.stock_seguridad, self.juego, self.cartas_por_mazo, self.tipo_mazo]


class Extra(Producto):
    """Accesorios y artículos de protección o almacenamiento."""

    def __init__(self, nombre, costo, precio, tipo, stock=0, stock_seguridad=5):
        super().__init__(nombre, costo, precio, stock, stock_seguridad)
        if tipo == "":
            print(f"Aviso: tipo de accesorio vacío en '{nombre}'. Se asigna 'accesorio'.")
            tipo = "accesorio"
        self.tipo = tipo

    def descripcion(self):
        return f"Extra [{self.tipo}] - {self.nombre}"

    def a_fila_csv(self):
        return ["Extra", self.nombre, self.costo, self.precio, self.stock,
                self.stock_seguridad, "", "", self.tipo]


# ==========================================
# JERARQUÍA DE MOVIMIENTOS
# ==========================================

class Movimiento(ABC):
    """Clase abstracta base para registrar entradas y salidas de caja."""

    def __init__(self, tipo, producto, cantidad, precio_unitario, fecha=None):
        self.tipo = tipo
        self.producto = producto
        self.cantidad = cantidad
        self.precio_unitario = precio_unitario
        if fecha is None:
            self.fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        else:
            self.fecha = fecha

    def total(self):
        return self.cantidad * self.precio_unitario

    @abstractmethod
    def efecto_en_caja(self):
        pass


class Compra(Movimiento):
    """Compra al proveedor (egreso de caja, entrada de stock)."""

    def __init__(self, producto, cantidad, fecha=None, costo_historico=None):
        if costo_historico is None:
            costo = producto.costo
        else:
            costo = costo_historico
        super().__init__("COMPRA", producto, cantidad, costo, fecha)

    def efecto_en_caja(self):
        return -self.total()


class Venta(Movimiento):
    """Venta al cliente (ingreso a caja, salida de stock)."""

    def __init__(self, producto, cantidad, fecha=None, precio_historico=None, costo_historico=None):
        if precio_historico is None:
            precio = producto.precio
        else:
            precio = precio_historico
        super().__init__("VENTA", producto, cantidad, precio, fecha)

        if costo_historico is None:
            self.costo_unitario = producto.costo
        else:
            self.costo_unitario = costo_historico

    def efecto_en_caja(self):
        return self.total()

    def utilidad(self):
        return (self.precio_unitario - self.costo_unitario) * self.cantidad


# ==========================================
# GESTOR DE ARCHIVOS CSV (SOLID - SRP)
# ==========================================

class GestorArchivos:
    """Se encarga únicamente de guardar y cargar datos en archivos CSV."""

    def __init__(self, archivo_productos="productos.csv", archivo_movimientos="movimientos.csv"):
        self.archivo_productos = archivo_productos
        self.archivo_movimientos = archivo_movimientos

    def guardar_datos(self, productos, movimientos):
        try:
            with open(self.archivo_productos, mode="w", newline="", encoding="utf-8") as archivo:
                escritor = csv.writer(archivo)
                escritor.writerow([
                    "categoria", "nombre", "costo", "precio", "stock",
                    "stock_seguridad", "juego", "cantidad_extra", "subtipo"
                ])
                for p in productos:
                    escritor.writerow(p.a_fila_csv())

            with open(self.archivo_movimientos, mode="w", newline="", encoding="utf-8") as archivo:
                escritor = csv.writer(archivo)
                escritor.writerow([
                    "tipo", "producto", "cantidad", "precio_unitario", "costo_unitario", "fecha"
                ])
                for m in movimientos:
                    if m.tipo == "VENTA":
                        costo_u = m.costo_unitario
                    else:
                        costo_u = m.precio_unitario
                    escritor.writerow([
                        m.tipo, m.producto.nombre, m.cantidad, m.precio_unitario, costo_u, m.fecha
                    ])
        except PermissionError:
            print("Error de permisos: cierra los archivos CSV si están abiertos en Excel.")
        except OSError as error:
            print(f"Error al guardar archivos: {error}")

    def cargar_datos(self, inventario):
        # 1. Cargar productos
        try:
            with open(self.archivo_productos, mode="r", newline="", encoding="utf-8") as archivo:
                lector = csv.reader(archivo)
                filas = list(lector)
                for i in range(1, len(filas)):
                    fila = filas[i]
                    try:
                        cat = fila[0]
                        nombre = fila[1]
                        costo = float(fila[2])
                        precio = float(fila[3])
                        stock = int(fila[4])
                        stock_seg = int(fila[5])
                        juego = fila[6]
                        cant_extra = fila[7]
                        subtipo = fila[8]

                        if cat == "Sobre":
                            prod = Sobre(nombre, costo, precio, juego, int(cant_extra), stock, stock_seg)
                        elif cat == "CajaDeSobres":
                            prod = CajaDeSobres(nombre, costo, precio, juego, int(cant_extra), stock, stock_seg)
                        elif cat == "Mazo":
                            prod = Mazo(nombre, costo, precio, juego, subtipo, int(cant_extra), stock, stock_seg)
                        elif cat == "Extra":
                            prod = Extra(nombre, costo, precio, subtipo, stock, stock_seg)
                        else:
                            print(f"Aviso (fila {i + 1}): categoría '{cat}' desconocida.")
                            continue

                        inventario.agregar_producto(prod)
                    except (ValueError, IndexError) as error:
                        print(f"Error en '{self.archivo_productos}' (fila {i + 1}): {error}")

            print(f"Se cargaron {len(inventario.productos)} productos.")
        except FileNotFoundError:
            print(f"Aviso: '{self.archivo_productos}' no existe aún. Se creará al guardar.")
        except PermissionError:
            print(f"Error: sin permisos para leer '{self.archivo_productos}'.")
        except OSError as error:
            print(f"Error de lectura en '{self.archivo_productos}': {error}")

        # 2. Cargar movimientos
        try:
            with open(self.archivo_movimientos, mode="r", newline="", encoding="utf-8") as archivo:
                lector = csv.reader(archivo)
                filas = list(lector)
                for i in range(1, len(filas)):
                    fila = filas[i]
                    try:
                        tipo = fila[0]
                        nombre_prod = fila[1]
                        cantidad = int(fila[2])
                        precio_u = float(fila[3])
                        costo_u = float(fila[4])
                        fecha = fila[5]

                        prod = inventario.obtener(nombre_prod)
                        if prod is None:
                            print(f"Aviso (fila {i + 1}): producto '{nombre_prod}' no encontrado.")
                            continue

                        if tipo == "COMPRA":
                            mov = Compra(prod, cantidad, fecha=fecha, costo_historico=costo_u)
                        elif tipo == "VENTA":
                            mov = Venta(prod, cantidad, fecha=fecha, precio_historico=precio_u, costo_historico=costo_u)
                        else:
                            continue

                        inventario.movimientos.append(mov)
                    except (ValueError, IndexError) as error:
                        print(f"Error en '{self.archivo_movimientos}' (fila {i + 1}): {error}")

            print(f"Se cargaron {len(inventario.movimientos)} movimientos.")
        except FileNotFoundError:
            print(f"Aviso: '{self.archivo_movimientos}' no existe aún. Se creará al guardar.")
        except PermissionError:
            print(f"Error: sin permisos para leer '{self.archivo_movimientos}'.")
        except OSError as error:
            print(f"Error de lectura en '{self.archivo_movimientos}': {error}")


# ==========================================
# INVENTARIO (LÓGICA DE NEGOCIO)
# ==========================================

class Inventario:
    """Administra productos, movimientos, alertas y saldo en caja."""

    def __init__(self, gestor_archivos):
        self.productos = []
        self.movimientos = []
        self.gestor = gestor_archivos

    def agregar_producto(self, producto):
        if self.obtener(producto.nombre) is not None:
            print(f"Aviso: el producto '{producto.nombre}' ya existe en el inventario.")
            return False
        self.productos.append(producto)
        return True

    def obtener(self, nombre):
        for producto in self.productos:
            if producto.nombre == nombre:
                return producto
        return None

    def registrar_compra(self, nombre_producto, cantidad):
        producto = self.obtener(nombre_producto)
        if producto is None:
            print(f"Error: no se encontró el producto '{nombre_producto}'.")
            return None
        if not producto.comprar(cantidad):
            return None
        compra = Compra(producto, cantidad)
        self.movimientos.append(compra)
        self.gestor.guardar_datos(self.productos, self.movimientos)
        return compra

    def registrar_venta(self, nombre_producto, cantidad):
        producto = self.obtener(nombre_producto)
        if producto is None:
            print(f"Error: no se encontró el producto '{nombre_producto}'.")
            return None
        if not producto.vender(cantidad):
            return None
        venta = Venta(producto, cantidad)
        self.movimientos.append(venta)
        self.gestor.guardar_datos(self.productos, self.movimientos)
        return venta

    def alertas_stock_bajo(self):
        alertas = []
        for p in self.productos:
            if p.bajo_seguridad():
                alertas.append(p)
        return alertas

    def saldo(self):
        total_caja = 0
        for m in self.movimientos:
            total_caja = total_caja + m.efecto_en_caja()
        return total_caja

    def reporte(self):
        if len(self.productos) == 0:
            print("\nEl inventario está vacío. Registra productos en la opción 7.")
            return
        print("\n=== REPORTE DE INVENTARIO ===")
        for i in range(len(self.productos)):
            p = self.productos[i]
            alerta = ""
            if p.bajo_seguridad():
                alerta = " [STOCK BAJO]"
            print(
                f"{i + 1}. {p.descripcion()} | "
                f"Costo: ${p.costo:.2f} | Precio: ${p.precio:.2f} | "
                f"Stock: {p.stock} (Mín: {p.stock_seguridad}){alerta}"
            )
        print(f"\nMovimientos registrados: {len(self.movimientos)}")
        print(f"Saldo en caja: ${self.saldo():.2f}")


# ==========================================
# MENÚ POR CONSOLA E INTERACCIÓN
# ==========================================

class MenuConsola:
    """Interfaz por consola para operar y alimentar el inventario."""

    def __init__(self, inventario):
        self.inventario = inventario

    def leer_entero(self, mensaje):
        try:
            return int(input(mensaje))
        except ValueError:
            print("Error: debes ingresar un número entero válido.")
            return None

    def leer_flotante(self, mensaje):
        try:
            return float(input(mensaje))
        except ValueError:
            print("Error: debes ingresar un número decimal válido.")
            return None

    def leer_texto(self, mensaje):
        texto = input(mensaje)
        if texto == "":
            print("Error: este campo no puede quedar vacío.")
            return None
        return texto

    def mostrar_productos_numerados(self):
        print("\n--- PRODUCTOS DISPONIBLES ---")
        for i in range(len(self.inventario.productos)):
            p = self.inventario.productos[i]
            print(f"{i + 1}. {p.nombre} (Stock: {p.stock}, Precio: ${p.precio:.2f})")

    def seleccionar_producto(self):
        if len(self.inventario.productos) == 0:
            print("\nNo hay productos registrados en el inventario.")
            return None
        self.mostrar_productos_numerados()
        numero = self.leer_entero("Selecciona el número de producto: ")
        if numero is None:
            return None
        indice = numero - 1
        if indice < 0 or indice >= len(self.inventario.productos):
            print("Error: número de producto fuera de rango.")
            return None
        return self.inventario.productos[indice]

    def opcion_registrar_producto(self):
        print("\n=== REGISTRAR NUEVO PRODUCTO ===")
        print("1. Sobre individual")
        print("2. Caja de sobres")
        print("3. Mazo preconstruido")
        print("4. Extra / Accesorio")
        tipo_op = input("Selecciona el tipo de producto: ")

        if tipo_op != "1" and tipo_op != "2" and tipo_op != "3" and tipo_op != "4":
            print("Opción no válida.")
            return

        nombre = self.leer_texto("Nombre del producto: ")
        if nombre is None:
            return
        if self.inventario.obtener(nombre) is not None:
            print(f"Error: ya existe un producto llamado '{nombre}'.")
            return

        costo = self.leer_flotante("Costo de compra ($): ")
        if costo is None:
            return
        precio = self.leer_flotante("Precio de venta ($): ")
        if precio is None:
            return
        stock = self.leer_entero("Stock inicial: ")
        if stock is None:
            return
        stock_seg = self.leer_entero("Stock mínimo de seguridad: ")
        if stock_seg is None:
            return

        nuevo_producto = None

        if tipo_op == "1":
            juego = self.leer_texto("Juego TCG (ej. Pokémon, Yu-Gi-Oh!): ")
            cartas = self.leer_entero("Cartas por sobre: ")
            if juego is not None and cartas is not None:
                nuevo_producto = Sobre(nombre, costo, precio, juego, cartas, stock, stock_seg)

        elif tipo_op == "2":
            juego = self.leer_texto("Juego TCG: ")
            sobres = self.leer_entero("Sobres por caja: ")
            if juego is not None and sobres is not None:
                nuevo_producto = CajaDeSobres(nombre, costo, precio, juego, sobres, stock, stock_seg)

        elif tipo_op == "3":
            juego = self.leer_texto("Juego TCG: ")
            tipo_mazo = self.leer_texto("Tipo de mazo (ej. Starter Deck, Commander): ")
            cartas = self.leer_entero("Cartas por mazo: ")
            if juego is not None and tipo_mazo is not None and cartas is not None:
                nuevo_producto = Mazo(nombre, costo, precio, juego, tipo_mazo, cartas, stock, stock_seg)

        elif tipo_op == "4":
            subtipo = self.leer_texto("Tipo de accesorio (ej. micas, carpeta, tapete): ")
            if subtipo is not None:
                nuevo_producto = Extra(nombre, costo, precio, subtipo, stock, stock_seg)

        if nuevo_producto is not None and self.inventario.agregar_producto(nuevo_producto):
            self.inventario.gestor.guardar_datos(self.inventario.productos, self.inventario.movimientos)
            print(f"Producto registrado y guardado con éxito: {nuevo_producto.descripcion()}")

    def opcion_compra(self):
        producto = self.seleccionar_producto()
        if producto is None:
            return
        cantidad = self.leer_entero(f"Cantidad a comprar de '{producto.nombre}': ")
        if cantidad is None:
            return
        compra = self.inventario.registrar_compra(producto.nombre, cantidad)
        if compra is not None:
            print(
                f"Compra registrada: +{compra.cantidad} '{producto.nombre}'. "
                f"Egreso: ${compra.total():.2f}. Stock actual: {producto.stock}"
            )

    def opcion_venta(self):
        producto = self.seleccionar_producto()
        if producto is None:
            return
        cantidad = self.leer_entero(f"Cantidad a vender de '{producto.nombre}': ")
        if cantidad is None:
            return
        venta = self.inventario.registrar_venta(producto.nombre, cantidad)
        if venta is not None:
            print(
                f"Venta registrada: -{venta.cantidad} '{producto.nombre}'. "
                f"Ingreso: ${venta.efecto_en_caja():.2f} | Utilidad: ${venta.utilidad():.2f}. "
                f"Stock actual: {producto.stock}"
            )
            if producto.bajo_seguridad():
                print(
                    f"ALERTA: '{producto.nombre}' quedó en o por debajo del margen de seguridad "
                    f"({producto.stock}/{producto.stock_seguridad})."
                )

    def opcion_desglosar(self):
        cajas = []
        sobres = []
        for p in self.inventario.productos:
            categoria = p.a_fila_csv()[0]
            if categoria == "CajaDeSobres":
                cajas.append(p)
            elif categoria == "Sobre":
                sobres.append(p)

        if len(cajas) == 0:
            print("\nNo hay cajas de sobres registradas.")
            return

        print("\n--- CAJAS DE SOBRES ---")
        for i in range(len(cajas)):
            c = cajas[i]
            print(f"{i + 1}. {c.descripcion()} (Stock: {c.stock})")

        num_caja = self.leer_entero("Selecciona la caja a desglosar: ")
        if num_caja is None:
            return
        idx_caja = num_caja - 1
        if idx_caja < 0 or idx_caja >= len(cajas):
            print("Error: número de caja inválido.")
            return
        caja = cajas[idx_caja]

        sobres_compatibles = []
        for s in sobres:
            if s.juego == caja.juego:
                sobres_compatibles.append(s)

        if len(sobres_compatibles) == 0:
            print(f"Error: no hay sobres individuales registrados para {caja.juego}.")
            return
        sobre = sobres_compatibles[0]

        cantidad_cajas = self.leer_entero(f"¿Cuántas cajas de '{caja.nombre}' deseas desglosar?: ")
        if cantidad_cajas is None:
            return
        if caja.desglosar(sobre, cantidad_cajas):
            self.inventario.gestor.guardar_datos(self.inventario.productos, self.inventario.movimientos)
            print(
                f"Desglose exitoso: -{cantidad_cajas} '{caja.nombre}' -> "
                f"+{cantidad_cajas * caja.sobres_por_caja} '{sobre.nombre}'."
            )

    def opcion_alertas(self):
        alertas = self.inventario.alertas_stock_bajo()
        if len(alertas) == 0:
            print("\nNo hay productos por debajo del margen de seguridad.")
            return
        print("\n=== ALERTAS DE STOCK BAJO ===")
        for p in alertas:
            print(f"- {p.nombre}: stock actual {p.stock} (margen de seguridad: {p.stock_seguridad})")

    def opcion_movimientos(self):
        if len(self.inventario.movimientos) == 0:
            print("\nAún no hay movimientos registrados.")
            return
        print("\n=== HISTORIAL DE MOVIMIENTOS ===")
        for m in self.inventario.movimientos:
            print(
                f"[{m.fecha}] {m.tipo} | {m.producto.nombre} x{m.cantidad} | "
                f"Efecto en caja: ${m.efecto_en_caja():.2f}"
            )
        print(f"Saldo total en caja: ${self.inventario.saldo():.2f}")

    def ejecutar(self):
        salir = False
        while not salir:
            print("\n==============================")
            print("    INVENTARIO TIENDA TCG")
            print("==============================")
            print("1. Ver reporte de inventario")
            print("2. Registrar compra al proveedor")
            print("3. Registrar venta al cliente")
            print("4. Ver alertas de stock bajo")
            print("5. Desglosar caja en sobres")
            print("6. Ver historial de movimientos y saldo")
            print("7. Registrar nuevo producto")
            print("0. Salir")

            opcion = input("Elige una opción: ")
            if opcion == "1":
                self.inventario.reporte()
            elif opcion == "2":
                self.opcion_compra()
            elif opcion == "3":
                self.opcion_venta()
            elif opcion == "4":
                self.opcion_alertas()
            elif opcion == "5":
                self.opcion_desglosar()
            elif opcion == "6":
                self.opcion_movimientos()
            elif opcion == "7":
                self.opcion_registrar_producto()
            elif opcion == "0":
                self.inventario.gestor.guardar_datos(self.inventario.productos, self.inventario.movimientos)
                print("Datos guardados. Saliendo del sistema...")
                salir = True
            else:
                print("Opción no válida. Intenta de nuevo.")


if __name__ == "__main__":
    gestor = GestorArchivos()
    inventario = Inventario(gestor)
    gestor.cargar_datos(inventario)
    menu = MenuConsola(inventario)
    menu.ejecutar() 