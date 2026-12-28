import sqlite3
from colorama import Fore, Style, init
# Inicializar colorama
init(autoreset=True)

conexion = sqlite3.connect("inventario.db")
cursor = conexion.cursor()

cursor.execute('''
    CREATE TABLE IF NOT EXISTS productos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        descripcion TEXT,
        cantidad INTEGER NOT NULL,
        precio REAL NOT NULL,
        categoria TEXT 
    )
''')

conexion.commit()

def registrar_producto():
    
    '''Se solicitan los datos para registrar el producto'''
    try:#*en las que son obligatorias
        nombre = input("*Ingresa nombre del producto: ").strip().capitalize()
        descripcion = input("Ingrese una breve descripcion: ").strip()
        cantidad = input("*Ingrese cantidad: ").strip()
        precio = input("*Ingrese precio: ").strip()
        categoria = input("Ingrese categoria: ").strip()

        #Validar los campos que no pueden faltar
        if not nombre or not cantidad or not precio:
            print(Fore.RED + "\nERROR.Los campos de nombre, cantidad y precio no pueden estar vacios.\n")
            return
        
        #Validar que sean numeros
        elif not cantidad.isdigit() or not precio.isdigit():
            print(Fore.RED + "\nERROR.Cantidad y precio deben ser numericos.\n")
            return
        
        #Validar que sean positivos
        elif int(cantidad)<=0 or int(precio)<=0:
            print(Fore.RED + "\nError.Cantidad y precio deben ser valores positivos.")
            return
        #convierto cantidad en entero y precio en real
        cantidad = int(cantidad)
        precio = float(precio)
        cursor.execute('''
            INSERT INTO productos(nombre, descripcion, cantidad, precio, categoria)
            VALUES( ?, ?, ?, ?, ?)                      
            ''', (nombre, descripcion, cantidad, precio, categoria))
        
        conexion.commit()
        print(Fore.GREEN + f"\nEl producto {nombre} se registro correctamente")

    except sqlite3.Error as e:
        print(Fore.RED + f"\nError en la base de datos: {e}")

def visualizar_productos():

    '''Muestra los productos registrados si es que hay'''
    try:
        cursor.execute("SELECT * FROM productos")
        productos = cursor.fetchall()
        #Verifico que haya productos
        if not productos:
            print(Fore.YELLOW + "No hay productos.")
            return
        print(Fore.YELLOW +"\nLISTA DE PRODUCTOS:")
        for producto in productos:
            print(f"ID: {producto[0]}, Nombre: {producto[1]}, Descripcion: {producto[2]}, Cantidad: {producto[3]}, Precio: {producto[4]}, Categoria: {producto[5]}")
    except sqlite3.Error as e:
        print(f"\nError en la base de datos: {e}")

def actualizar_producto():

    '''Permite al usuario modificar el precio o la cantidad del producto mediante su id'''
    try:
        id = input(Fore.CYAN +"\nIngrese ID del producto que desea modificar:").strip()

        cursor.execute("SELECT * FROM productos WHERE id = ?",(id,))
        producto = cursor.fetchone()

        if not producto:
            print(Fore.RED +"\nID de producto no existe.\n")
            return
        
        '''Da la opcion al usuario de cargar o no un nuevo precio o una nueva cantidad'''

        opcion1 = input(Fore.CYAN +"Desea modificar el precio? S/N").lower()
        if opcion1 == 's':
            nuevo_precio = input(Fore.CYAN +"Ingrese el nuevo precio: ").strip()
            if  not nuevo_precio.isdigit():
                print(Fore.RED +"Error. Tiene que ser numerico.")
                return
            if int(nuevo_precio)<=0:
                print(Fore.RED +"Error. Debe ser positivo.")
                return
            #CARGO EL NUEVO PRECIO
            cursor.execute(
                "UPDATE productos SET precio = ? WHERE id = ?",(nuevo_precio,id))
            print(Fore.GREEN +"\nProducto actualizado correctamente\n")
            
        opcion2 = input(Fore.CYAN +"Desea modificar la cantidad? S/N").lower()
        if opcion2 == 's':
            nueva_cantidad = input(Fore.CYAN +"Ingrese nueva cantidad: ").strip()
            if  not nueva_cantidad.isdigit():
                print(Fore.RED +"Error. Tiene que ser numerico.")
                return
            if int(nueva_cantidad)<=0:
                print(Fore.RED +"Error. Debe ser positivo.")
                return
            #CARGO NUEVA CANTIDAD
            cursor.execute(
                "UPDATE productos SET cantidad = ? WHERE id = ?",(nueva_cantidad,id))
            print(Fore.GREEN +"\nProducto actualizado correctamente\n")

        conexion.commit()
    except sqlite3.Error as e:
        print(Fore.RED +f"\nError en la base de datos: {e}")

def eliminar_producto():

    '''Permite al usuario eliminar un producto a traves de su id'''
    try:
        cursor.execute("SELECT id, nombre, descripcion FROM productos")
        productos = cursor.fetchall()
        #verifico si hay productos, si no hay dar aviso y salir
        if not productos:
            print(Fore.YELLOW +"\nNo hay productos disponibles.")
            return
        #si hay productos muestro la lista
        print(Fore.YELLOW +"\nLISTA DE PRODUCTOS: ")
        for producto in productos:
            print(f"ID: {producto[0]}, NOMBRE: {producto[1]}, DESCRIPCION: {producto[2]}")
        #le pido al usuario el id del producto a eliminar
        id_producto = input(Fore.YELLOW +"\nIngrese el id del producto que desea eliminar: ").strip()
        #verifico que el producto sea numerico
        if not id_producto.isdigit():
            print(Fore.RED +"\nDato invalido, tiene que ser numerico.")
            return
        #busco al alumno en la base de datos

        cursor.execute("SELECT id, nombre, descripcion FROM productos WHERE id = ?",(id_producto,))
        producto = cursor.fetchone()
        #en caso de no encontrar el id avisar y salir
        if not producto:
            print(Fore.RED +"\nNo se encontro un producto con ese ID.")
            return
        #confirmar si el usuario desea eliminar el producto
        confirmacion = input(f"\nConfirma que desea eliminar el producto ID: {producto[0]}, NOMBRE {producto[1]}, DESCRIPCION: {producto[2]} S/N?").strip().lower()

        if confirmacion != 's':
            print(Fore.YELLOW +"\nCancelando eliminacion...")
            return
        cursor.execute("DELETE FROM productos WHERE id = ?",(id_producto,))
        conexion.commit()
        print(Fore.GREEN +f"\nEl producto ID: {producto[0]}, NOMBRE: {producto[1]} fue eliminado correctamente.")
    except sqlite3.Error as e:
        print(Fore.RED +f"\nError en la base de datos: {e}")

def busqueda_producto():
    
    '''Permite al usuario buscar un producto por su nombre o categoria de manera opcional'''
    try:
        opcion = input(Fore.CYAN +"\nIngrese la opcion que desea.\nBuscar producto por 1)Nombre, 2)Categoria.").strip()
        #el usuario busca el producto por nombre
        if opcion == '1':
            buscar_nombre = input(Fore.CYAN +"Ingrese el nombre del producto: ").strip().capitalize()
            cursor.execute("SELECT * FROM productos WHERE nombre = ?",(buscar_nombre,))
            productos = cursor.fetchall()
            #si no se encuentra el producto avisa y sale
            if not productos:
                print(Fore.YELLOW +"\nNo se encontro productos con ese nombre.\n")
                return
            #si se encuentra muestra la lista de productos con ese nombre
            print(Fore.CYAN +f"\nProductos con el NOMBRE: {buscar_nombre}.")
            for producto in productos:
                print(f"ID: {producto[0]}, NOMBRE: {producto[1]}, Descripcion: {producto[2]}, Cantidad: {producto[3]}, Precio: {producto[4]}, Categoria: {producto[5]} ") 
        #el usuario busca el producto por su categoria
        elif opcion == '2':
            buscar_categoria = input(Fore.CYAN +"Ingrese la categoria del producto: ").strip()
            cursor.execute("SELECT * FROM productos WHERE categoria = ?",(buscar_categoria,))
            productos = cursor.fetchall()
            #avisa si no se encontro la categoria y sale
            if not productos:
                print(Fore.RED +"\nNo se encontro productos con esa categoria.")
                return
            #si la encuentra muestra la lista de productos con esa categoria
            print(Fore.CYAN +f"Productos con CATEGORIA: {buscar_categoria}.")
            for producto in productos:
                print(f"ID: {producto[0]}, NOMBRE: {producto[1]}, Descripcion: {producto[2]}, Cantidad: {producto[3]}, Precio: {producto[4]}, Categoria: {producto[5]} ")  
        else: #si se ingresa una opion que no sea 1 o 2 avisa que no es valida
            print(Fore.RED +"Error.Opcion invalida.")
            return
    except sqlite3.Error as e:
        print(Fore.RED +f"\nError en la base de datos: {e}")

def reporte_producto():
    
    '''Permite reportar si el producto tiene una cantidad igual o inferior a un limite especificado por el usuario'''
    try:
        cantidad_limite = input(Fore.MAGENTA+"\nIngrese la cantidad limite que debe tener los producto: ").strip()
        #verifico si el valor ingresado es un numero
        if not cantidad_limite.isdigit():
            print(Fore.RED +"\nERROR. La cantidad debe ser un numero.\n")
            return
        cantidad_limite = int(cantidad_limite)

        cursor.execute("SELECT * FROM productos WHERE cantidad <= ?",(cantidad_limite,))
        productos = cursor.fetchall()
        #muestro los productos que tienen igual o menor cantidad de lo que ingreso el usuario
        if not productos:
            print(Fore.RED +f"\nNo se encontraron productos con cantidad = {cantidad_limite} o menos")
            return
        print(Fore.MAGENTA +f"\nSE REPORTAN LOS SIGUIENTES PRODUCTOS CON CANTIDAD {cantidad_limite} O MENOS:")
        for producto in productos:
            print(f"ID: {producto[0]}, NOMBRE: {producto[1]}, Descripcion: {producto[2]}, Cantidad: {producto[3]}, Precio: {producto[4]}, Categoria: {producto[5]} ") 
    except sqlite3.Error as e:
        print(f"\nError en la base de datos: {e}")

def menu_productos():
    
    '''Menu que permite al usuario seleccionar la opcion que desea realizar'''

    print(Fore.CYAN +"----------BIENVENIDO AL MENU PRINCIPAL----------")
    while True:
        print(Fore.CYAN + "\n---Menu para la gestion de productos. Seleccione la opcion que desee realizar.---")
        print(Fore.CYAN + "1. REGISTRAR PRODUCTO")
        print(Fore.CYAN + "2. VISUALIZAR PRODUCTOS")
        print(Fore.CYAN + "3. ACTUALIZAR PRODUCTO")
        print(Fore.CYAN + "4. ELIMINAR PRODUCTO")
        print(Fore.CYAN + "5. BUSCAR PRODUCTO")
        print(Fore.CYAN + "6. REPORTAR PRODUCTO")
        print(Fore.CYAN + "7. SALIR")

        opcion = input(Fore.CYAN + "\nSelecciona una opcion.").strip()

        if opcion == '1':
            registrar_producto()
        elif opcion == '2':
            visualizar_productos()
        elif opcion == '3':
            actualizar_producto()
        elif opcion == '4':
            eliminar_producto()
        elif opcion == '5':
            busqueda_producto()
        elif opcion == '6':
            reporte_producto()
        elif opcion == '7':
            print(Fore.CYAN + "\nSaliendo del Sistema......")
            break
        else:
            print(Fore.RED + "\nOPCION INVALIDA. VUELVA A INGRESAR.")

#Ejecutar el menu principal

menu_productos()

#Al salir del menu cerrar la coneccion

conexion.close()
