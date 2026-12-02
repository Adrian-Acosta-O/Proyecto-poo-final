from abc import ABC, abstractmethod
from datetime import datetime


# ==========================================
# EXCEPCIONES PERSONALIZADAS
# ==========================================

class InventarioError(Exception):
    """Excepción base para errores del sistema de inventario."""
    pass


class StockInsuficienteError(InventarioError):
    """Se lanza cuando no hay suficiente stock para realizar una operación."""
    pass


class CantidadInvalidaError(InventarioError):
    """Se lanza cuando la cantidad ingresada es menor o igual a cero."""
    pass


class ProductoNoEncontradoError(InventarioError):
    """Se lanza cuando no se encuentra un producto en el inventario."""
    pass


# ==========================================
# JERARQUÍA DE PRODUCTOS
# ==========================================

class Producto(ABC):
    """Clase abstracta base para todos los productos de la tienda TCG."""

    def __init__(self, nombre, costo, precio, stock=0, stock_seguridad=5):
        self.nombre = nombre
        self.costo = costo
        self.precio = precio
        self._stock = stock
        self.stock_seguridad = stock_seguridad

    @property
    def stock(self):
        return self._stock

    def comprar(self, cantidad):
        if cantidad <= 0:
            raise CantidadInvalidaError("La cantidad a comprar debe ser mayor a cero.")
        self._stock += cantidad

    def vender(self, cantidad):
        if cantidad <= 0:
            raise CantidadInvalidaError("La cantidad a vender debe ser mayor a cero.")
        if cantidad > self._stock:
            raise StockInsuficienteError(
                f"Stock insuficiente para '{self.nombre}'. "
                f"Disponible: {self._stock}, solicitado: {cantidad}."
            )
        self._stock -= cantidad

    def bajo_seguridad(self):
        return self._stock <= self.stock_seguridad

    @abstractmethod
    def descripcion(self):
        pass


class Sobre(Producto):
    """Sobre individual de cartas coleccionables."""

    def __init__(self, nombre, costo, precio, juego, cartas_por_sobre, stock=0, stock_seguridad=10):
        super().__init__(nombre, costo, precio, stock, stock_seguridad)
        self.juego = juego
        self.cartas_por_sobre = cartas_por_sobre

    def descripcion(self):
        return (
            f"Sobre [{self.juego}] - {self.nombre} "
            f"({self.cartas_por_sobre} cartas/sobre)"
        )


class CajaDeSobres(Producto):
    """Caja sellada que contiene múltiples sobres."""

    def __init__(self, nombre, costo, precio, juego, sobres_por_caja, stock=0, stock_seguridad=2):
        super().__init__(nombre, costo, precio, stock, stock_seguridad)
        self.juego = juego
        self.sobres_por_caja = sobres_por_caja

    def descripcion(self):
        return (
            f"Caja de sobres [{self.juego}] - {self.nombre} "
            f"({self.sobres_por_caja} sobres/caja)"
        )

    def desglosar(self, sobre, n):
        """Convierte n cajas en (n * sobres_por_caja) sobres individuales."""
        if n <= 0:
            raise CantidadInvalidaError("La cantidad de cajas a desglosar debe ser mayor a cero.")
        if self.juego != sobre.juego:
            raise InventarioError(
                f"No se puede desglosar '{self.nombre}' ({self.juego}) "
                f"en '{sobre.nombre}' ({sobre.juego})."
            )
        self.vender(n)
        sobre.comprar(n * self.sobres_por_caja)


class Mazo(Producto):
    """Mazo preconstruido (Starter Deck / Structure Deck)."""

    def __init__(self, nombre, costo, precio, juego, tipo_mazo, cartas_por_mazo, stock=0, stock_seguridad=3):
        super().__init__(nombre, costo, precio, stock, stock_seguridad)
        self.juego = juego
        self.tipo_mazo = tipo_mazo
        self.cartas_por_mazo = cartas_por_mazo

    def descripcion(self):
        return (
            f"Mazo [{self.juego}] - {self.nombre} "
            f"({self.tipo_mazo}, {self.cartas_por_mazo} cartas)"
        )


class Extra(Producto):
    """Accesorios y artículos de protección o almacenamiento."""

    def __init__(self, nombre, costo, precio, tipo, stock=0, stock_seguridad=5):
        super().__init__(nombre, costo, precio, stock, stock_seguridad)
        self.tipo = tipo

    def descripcion(self):
        return f"Extra [{self.tipo}] - {self.nombre}"


# ==========================================
# JERARQUÍA DE MOVIMIENTOS
# ==========================================

class Movimiento(ABC):
    """Clase abstracta base para registrar entradas y salidas de caja."""

    def __init__(self, producto, cantidad, precio_unitario, fecha=None):
        self.producto = producto
        self.cantidad = cantidad
        self.precio_unitario = precio_unitario
        self.fecha = fecha if fecha is not None else datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def total(self):
        return self.cantidad * self.precio_unitario

    @abstractmethod
    def efecto_en_caja(self):
        pass


class Compra(Movimiento):
    """Compra al proveedor (egreso de caja, entrada de stock)."""

    def __init__(self, producto, cantidad, fecha=None):
        super().__init__(producto, cantidad, producto.costo, fecha)

    def efecto_en_caja(self):
        return -self.total()


class Venta(Movimiento):
    """Venta al cliente (ingreso a caja, salida de stock)."""

    def __init__(self, producto, cantidad, fecha=None):
        super().__init__(producto, cantidad, producto.precio, fecha)
        self.costo_unitario = producto.costo

    def efecto_en_caja(self):
        return self.total()

    def utilidad(self):
        return (self.precio_unitario - self.costo_unitario) * self.cantidad


# ==========================================
# INVENTARIO
# ==========================================

class Inventario:
    """Administra productos, movimientos, alertas y saldo en caja."""

    def __init__(self):
        self.productos = []
        self.movimientos = []

    def agregar_producto(self, producto):
        self.productos.append(producto)

    def buscar_producto(self, nombre):
        for producto in self.productos:
            if producto.nombre.lower() == nombre.lower():
                return producto
        raise ProductoNoEncontradoError(f"No se encontró el producto '{nombre}'.")

    def registrar_compra(self, nombre_producto, cantidad):
        producto = self.buscar_producto(nombre_producto)
        producto.comprar(cantidad)
        compra = Compra(producto, cantidad)
        self.movimientos.append(compra)
        return compra

    def registrar_venta(self, nombre_producto, cantidad):
        producto = self.buscar_producto(nombre_producto)
        producto.vender(cantidad)
        venta = Venta(producto, cantidad)
        self.movimientos.append(venta)
        return venta

    def alertas_stock_bajo(self):
        return [p for p in self.productos if p.bajo_seguridad()]

    def saldo(self):
        return sum(m.efecto_en_caja() for m in self.movimientos)

    def reporte(self):
        lineas = ["\n=== REPORTE DE INVENTARIO ==="]
        for idx, p in enumerate(self.productos, start=1):
            alerta = " [¡STOCK BAJO!]" if p.bajo_seguridad() else ""
            lineas.append(
                f"{idx}. {p.descripcion()} | "
                f"Costo: ${p.costo:.2f} | Precio: ${p.precio:.2f} | "
                f"Stock: {p.stock} (Mín: {p.stock_seguridad}){alerta}"
            )
        lineas.append(f"\nMovimientos registrados: {len(self.movimientos)}")
        lineas.append(f"Saldo en caja: ${self.saldo():.2f}")
        return "\n".join(lineas)


# ==========================================
# CARGA INICIAL Y MENÚ POR CONSOLA (FASE 1)
# ==========================================

def cargar_catalogo_inicial(inventario):
    """Carga los productos base del catálogo TCG."""
    productos_iniciales = [
        # Sobres individuales
        Sobre("Sobre Pokémon", 30, 50, "Pokémon", 10, stock=20, stock_seguridad=10),
        Sobre("Sobre Godzilla", 45, 70, "Godzilla", 8, stock=15, stock_seguridad=8),
        Sobre("Sobre Yu-Gi-Oh!", 55, 90, "Yu-Gi-Oh!", 9, stock=18, stock_seguridad=10),

        # Cajas de sobres y caja promocional
        CajaDeSobres("Caja de sobres Pokémon", 350, 500, "Pokémon", 12, stock=4, stock_seguridad=2),
        CajaDeSobres("Caja de sobres Godzilla", 480, 700, "Godzilla", 12, stock=3, stock_seguridad=2),
        CajaDeSobres("Caja de sobres Yu-Gi-Oh!", 620, 900, "Yu-Gi-Oh!", 12, stock=3, stock_seguridad=2),
        CajaDeSobres("Caja promocional Pokémon", 450, 650, "Pokémon", 6, stock=3, stock_seguridad=2),

        # Mazos preconstruidos
        Mazo("Mazo Pokémon", 160, 250, "Pokémon", "Starter Deck", 60, stock=6, stock_seguridad=3),
        Mazo("Mazo Godzilla", 190, 300, "Godzilla", "Starter Deck", 50, stock=5, stock_seguridad=3),
        Mazo("Mazo Magic: The Gathering", 230, 350, "Magic: The Gathering", "Starter Deck", 60, stock=4, stock_seguridad=3),

        # Extras (Protección, almacenamiento y accesorios)
        Extra("Protectores rígidos", 40, 70, "protector rígido", stock=15, stock_seguridad=5),
        Extra("Caja para mazos", 75, 120, "caja para mazos", stock=10, stock_seguridad=4),
        Extra("Carpeta para cartas", 130, 200, "carpeta", stock=8, stock_seguridad=3),
        Extra("Tapete de juego", 160, 250, "tapete", stock=6, stock_seguridad=3),
    ]
    for producto in productos_iniciales:
        inventario.agregar_producto(producto)


class MenuConsola:
    """Interfaz por consola para operar el inventario en Fase 1."""

    def __init__(self, inventario):
        self.inventario = inventario

    def mostrar_productos_numerados(self):
        print("\n--- PRODUCTOS DISPONIBLES ---")
        for i, p in enumerate(self.inventario.productos, start=1):
            print(f"{i}. {p.nombre} (Stock: {p.stock}, Precio: ${p.precio:.2f})")

    def seleccionar_producto(self):
        self.mostrar_productos_numerados()
        indice = int(input("Selecciona el número de producto: ")) - 1
        if indice < 0 or indice >= len(self.inventario.productos):
            raise ProductoNoEncontradoError("Número de producto fuera de rango.")
        return self.inventario.productos[indice]

    def opcion_compra(self):
        producto = self.seleccionar_producto()
        cantidad = int(input(f"Cantidad a comprar de '{producto.nombre}': "))
        compra = self.inventario.registrar_compra(producto.nombre, cantidad)
        print(
            f"Compra registrada: +{compra.cantidad} '{producto.nombre}'. "
            f"Egreso: ${abs(compra.efecto_en_caja()):.2f}. Stock actual: {producto.stock}"
        )

    def opcion_venta(self):
        producto = self.seleccionar_producto()
        cantidad = int(input(f"Cantidad a vender de '{producto.nombre}': "))
        venta = self.inventario.registrar_venta(producto.nombre, cantidad)
        print(
            f"Venta registrada: -{venta.cantidad} '{producto.nombre}'. "
            f"Ingreso: ${venta.efecto_en_caja():.2f} | Utilidad: ${venta.utilidad():.2f}. "
            f"Stock actual: {producto.stock}"
        )
        if producto.bajo_seguridad():
            print(
                f"¡ALERTA! '{producto.nombre}' quedó en o por debajo del margen de seguridad "
                f"({producto.stock}/{producto.stock_seguridad})."
            )

    def opcion_desglosar(self):
        cajas = [p for p in self.inventario.productos if isinstance(p, CajaDeSobres)]
        sobres = [p for p in self.inventario.productos if isinstance(p, Sobre)]

        print("\n--- CAJAS DE SOBRES ---")
        for i, c in enumerate(cajas, start=1):
            print(f"{i}. {c.descripcion()} (Stock: {c.stock})")
        idx_caja = int(input("Selecciona la caja a desglosar: ")) - 1
        if idx_caja < 0 or idx_caja >= len(cajas):
            raise ProductoNoEncontradoError("Número de caja inválido.")
        caja = cajas[idx_caja]

        sobres_compatibles = [s for s in sobres if s.juego == caja.juego]
        if not sobres_compatibles:
            raise ProductoNoEncontradoError(f"No hay sobres individuales registrados para {caja.juego}.")
        sobre = sobres_compatibles[0]

        cantidad_cajas = int(input(f"¿Cuántas cajas de '{caja.nombre}' deseas desglosar?: "))
        caja.desglosar(sobre, cantidad_cajas)
        print(
            f"Desglose exitoso: -{cantidad_cajas} '{caja.nombre}' -> "
            f"+{cantidad_cajas * caja.sobres_por_caja} '{sobre.nombre}'."
        )

    def opcion_alertas(self):
        alertas = self.inventario.alertas_stock_bajo()
        if not alertas:
            print("\nNo hay productos por debajo del margen de seguridad.")
            return
        print("\n=== ALERTAS DE STOCK BAJO ===")
        for p in alertas:
            print(f"- {p.nombre}: stock actual {p.stock} (margen de seguridad: {p.stock_seguridad})")

    def opcion_movimientos(self):
        if not self.inventario.movimientos:
            print("\nAún no hay movimientos registrados.")
            return
        print("\n=== HISTORIAL DE MOVIMIENTOS ===")
        for m in self.inventario.movimientos:
            tipo = "COMPRA" if isinstance(m, Compra) else "VENTA"
            print(
                f"[{m.fecha}] {tipo} | {m.producto.nombre} x{m.cantidad} | "
                f"Efecto en caja: ${m.efecto_en_caja():.2f}"
            )
        print(f"Saldo total en caja: ${self.inventario.saldo():.2f}")

    def ejecutar(self):
        while True:
            print("\n==============================")
            print("  INVENTARIO TIENDA TCG (F1)")
            print("==============================")
            print("1. Ver reporte de inventario")
            print("2. Registrar compra al proveedor")
            print("3. Registrar venta al cliente")
            print("4. Ver alertas de stock bajo")
            print("5. Desglosar caja en sobres")
            print("6. Ver historial de movimientos y saldo")
            print("0. Salir")

            opcion = input("Elige una opción: ").strip()
            try:
                if opcion == "1":
                    print(self.inventario.reporte())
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
                elif opcion == "0":
                    print("Saliendo del sistema...")
                    break
                else:
                    print("Opción no válida. Intenta de nuevo.")
            except InventarioError as e:
                print(f"Error de inventario: {e}")
            except ValueError:
                print("Error: debes ingresar un número entero válido.")


if __name__ == "__main__":
    inventario = Inventario()
    cargar_catalogo_inicial(inventario)
    menu = MenuConsola(inventario)
    menu.ejecutar()
