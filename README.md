# Proyecto Final de POO — Sistema de Inventario para Tienda TCG

Este es un **proyecto escolar de Programación Orientada a Objetos (POO)** desarrollado completamente en **lenguaje Python** (`proyecto-poo.py`).

---

## ¿De qué se trata?

El programa implementa la **Fase 1** de un sistema de gestión de inventario y flujo de caja para una **tienda de juegos de cartas coleccionables (TCG)**, operado mediante un menú interactivo en consola.

Permite administrar un catálogo de productos (sobres individuales, cajas de sobres, mazos preconstruidos y accesorios), registrar compras a proveedores y ventas a clientes, controlar el saldo en caja, detectar productos con stock bajo y desglosar cajas selladas en sobres individuales del mismo juego.

---

## ¿Cómo está distribuido el código?

Todo el código reside en [`proyecto-poo.py`](proyecto-poo.py) y está organizado en cuatro secciones principales:

1. **Jerarquía de productos (Herencia, Abstracción y Encapsulamiento)**
   - `Producto(ABC)`: clase abstracta base con atributos comunes (`nombre`, `costo`, `precio`, `_stock` encapsulado con `@property stock`, y `stock_seguridad`), métodos `comprar()`, `vender()`, `bajo_seguridad()` y el método abstracto `descripcion()`. Las validaciones de cantidad, stock y datos de construcción se realizan con `if/else`, devolviendo `True` o `False` en `comprar()` y `vender()`, y asignando valores por defecto seguros si algún dato inicial es inválido.
   - Subclases que implementan `descripcion()` (polimorfismo):
     - `Sobre`: sobres individuales (`juego`, `cartas_por_sobre`).
     - `CajaDeSobres`: cajas selladas (`juego`, `sobres_por_caja`) con el método `desglosar(sobre, n)` que valida con `if` y devuelve `True` o `False` al convertir cajas en sobres individuales del mismo juego.
     - `Mazo`: mazos preconstruidos (`juego`, `tipo_mazo`, `cartas_por_mazo`).
     - `Extra`: accesorios de protección y almacenamiento (`tipo`).

2. **Jerarquía de movimientos (Polimorfismo)**
   - `Movimiento(ABC)`: clase abstracta base que registra `producto`, `cantidad`, `precio_unitario` y `fecha`, calcula `total()` y define el método abstracto `efecto_en_caja()`.
   - `Compra(Movimiento)`: registra una entrada de stock al costo del producto; su `efecto_en_caja()` devuelve un valor negativo (egreso).
   - `Venta(Movimiento)`: registra una salida de stock al precio de venta; su `efecto_en_caja()` devuelve un valor positivo (ingreso) e incluye `utilidad()` para calcular la ganancia.

3. **Gestión central (`Inventario`)**
   - `Inventario`: administra las listas de `productos` y `movimientos`.
   - Métodos principales: `agregar_producto()` (evita duplicados por nombre), `obtener()` (devuelve `None` si el producto no existe, junto con `buscar_producto()`), `registrar_compra()` y `registrar_venta()` (solo registran el movimiento si la operación del producto devuelve `True`, de lo contrario devuelven `None`), `alertas_stock_bajo()`, `saldo()` y `reporte()`.

4. **Carga inicial y menú por consola (`Fase 1`)**
   - `cargar_catalogo_inicial(inventario)`: precarga 14 productos base (Pokémon, Godzilla, Yu-Gi-Oh!, Magic: The Gathering y accesorios).
   - `MenuConsola`: interfaz en consola con ciclo controlado por variable bandera (`salir = False`) y validación de entradas numéricas con `if` (`leer_entero()`), sin uso de `try/except` ni `break`.

---

## ¿Cómo funciona?

Al ejecutar el archivo, se crea una instancia de `Inventario`, se carga el catálogo inicial y se inicia `MenuConsola.ejecutar()`, que ofrece las siguientes opciones:

1. **Ver reporte de inventario:** lista todos los productos con su descripción, costo, precio, stock actual, margen de seguridad, etiqueta `[STOCK BAJO]` si aplica, total de movimientos y saldo en caja.
2. **Registrar compra al proveedor:** aumenta el stock del producto elegido y registra un movimiento `Compra` (egreso de caja).
3. **Registrar venta al cliente:** descuenta stock (validando existencias), registra una `Venta` (ingreso a caja), muestra la utilidad obtenida y avisa si el producto quedó en o por debajo de su stock de seguridad.
4. **Ver alertas de stock bajo:** muestra únicamente los productos cuyo stock es menor o igual a su margen de seguridad.
5. **Desglosar caja en sobres:** descuenta cajas de `CajaDeSobres` y suma los sobres correspondientes al `Sobre` compatible del mismo juego.
6. **Ver historial de movimientos y saldo:** muestra cada compra y venta con su fecha, producto, cantidad, efecto en caja y el saldo total acumulado.
0. **Salir:** finaliza el programa.

---

## Ejecución

Requiere **Python 3** (no necesita dependencias externas; solo usa los módulos estándar `abc` y `datetime`).

```bash
python proyecto-poo.py
```
## ejemplo de lap de oscar
este es un ejemplo de cambios que ando realizando desde la lap de oscar. 123 sdadqwdad adawfq3fasfas,odawd 
