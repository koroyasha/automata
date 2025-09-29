import re # Para trabajar con expresiones regulares
import sys # Para manejar argumentos de línea de comandos y salir del programa
import os # Para verificar la existencia de archivos y manejar rutas de manera más robusta

# define los nodos del árbol
class NodoArbol:
    
    def __init__(self, valor):
        self.valor = valor
        self.izquierda = None
        self.derecha = None

# define el árbol binario de búsqueda
class ArbolBinarioBusqueda:
    
    def __init__(self):
        self.raiz = None
    # Inserción de un valor en el árbol
    def insertar(self, valor):
        if self.raiz is None:
            self.raiz = NodoArbol(valor)
        else:
            self._insertar_recursivo(self.raiz, valor)

    # Inserción recursiva en el árbol
    def _insertar_recursivo(self, nodo, valor):
        if valor < nodo.valor:
            if nodo.izquierda is None:
                nodo.izquierda = NodoArbol(valor)
            else:
                self._insertar_recursivo(nodo.izquierda, valor)
        elif valor > nodo.valor:
            if nodo.derecha is None:
                nodo.derecha = NodoArbol(valor)
            else:
                self._insertar_recursivo(nodo.derecha, valor)
        return nodo
    
    # Búsqueda de un valor en el árbol
    def buscar(self, valor):
        return self._buscar_recursivo(self.raiz, valor)
    
    # Búsqueda recursiva en el árbol
    def _buscar_recursivo(self, nodo, valor):
        if nodo is None:
            return False
        if valor == nodo.valor:
            return True
        elif valor < nodo.valor:
            return self._buscar_recursivo(nodo.izquierda, valor)
        else:
            return self._buscar_recursivo(nodo.derecha, valor)

#Clase que contiene la lógica para el análisis léxico eficiente.
class AnalizadorLexico:
    
    def __init__(self):
        self.palabras_reservadas = ArbolBinarioBusqueda()
        
        # Patrones de tokens
        self.patrones = [
            ('Comentario', r'"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'|//.*|\/\*[\s\S]*?\*\/|#.*'),  # Soporta comentarios multilínea y de una sola línea
            ('OpLogico', r'&&|\|\||==|!=|<=|>=|<|>|!'),     # Operadores lógicos
            ('OpAritmetico', r'[\+\-\*/%]'), # Operadores aritméticos
            ('PI', r'\('), # Paréntesis izquierdo
            ('PD', r'\)'), # Paréntesis derecho
            ('CI', r'\['), # Corchete izquierdo
            ('CD', r'\]'), # Corchete derecho
            ('Puntocoma', r';'), # Punto y coma
            ('Igual', r'='), # Asignación
            ('Coma', r','), # Coma
            ('Comillas', r'"'), # Comillas
            ('ID', r'[a-zA-ZáéíóúÁÉÍÓÚ_][a-zA-Z0-9áéíóúÁÉÍÓÚ_]*'), # Identificadores
            ('Numero', r'\d+(\.\d+)?'), # Números
            ('Espacio', r'\s+'), # Espacios en blanco
        ]
        
        self.automata = re.compile(
            '|'.join(f'(?P<{nombre}>{patron})' for nombre, patron in self.patrones)
        )
    
    # Carga las palabras reservadas
    def cargar_palabras_reservadas(self, archivo_diccionario):
        if not os.path.exists(archivo_diccionario):
            print(f"Advertencia: No se encontró el archivo de diccionario en la ruta {archivo_diccionario}")
            return False
            
        try:
            with open(archivo_diccionario, 'r', encoding='utf-8') as f:
                for linea in f:
                    palabra = linea.strip()
                    if palabra:
                        self.palabras_reservadas.insertar(palabra)
            print(f"Palabras reservadas cargadas desde: {archivo_diccionario}")
            return True
        except Exception as e:
            print(f"Ocurrió un error al cargar el diccionario: {e}")
            return False
    
    # Método de análisis léxico
    def analizar(self, codigo):
        """Método de análisis eficiente usando finditer."""
        tokens = []
        errores = []
        
        for match in self.automata.finditer(codigo):
            tipo = match.lastgroup
            valor = match.group(tipo)
            
            if tipo == 'Espacio':
                continue
            
            if tipo == 'ID' and self.palabras_reservadas.buscar(valor):
                tokens.append(('Palabra Reservada', valor))
            elif tipo == 'ID':
                tokens.append(('Identificador', valor))
            else:
                tokens.append((tipo, valor))
        
        return tokens, errores
    
    # Genera el reporte del análisis léxico
    def generar_reporte(self, tokens, archivo_salida):
        with open(archivo_salida, 'w', encoding='utf-8') as f:
            f.write("Análisis Léxico\n")
            f.write("="*50 + "\n")
            f.write("{:<20} {:<30}\n".format("Token", "Valor"))
            f.write("-"*50 + "\n")
            
            for token in tokens:
                tipo, valor = token
                f.write("{:<20} {:<30}\n".format(tipo, valor))
            
            f.write("\nTotal de tokens encontrados: {}\n".format(len(tokens)))

def main():
    # Solicitar al usuario el nombre del archivo de entrada
    archivo_entrada = input("Por favor, ingrese el nombre del archivo .txt a analizar: ")
    
    # Asegurar que el archivo tenga la extensión .txt
    if not archivo_entrada.endswith('.txt'):
        archivo_entrada += '.txt'
    
    # Nombres de archivo fijos
    archivo_salida = "analisis_lexico.txt"
    archivo_diccionario = "diccionario.txt"
    
    analizador = AnalizadorLexico()
    
    # Cargar diccionario y salir si no se encuentra
    if not analizador.cargar_palabras_reservadas(archivo_diccionario):
        sys.exit()
        
    try:
        with open(archivo_entrada, 'r', encoding='utf-8') as f:
            codigo = f.read()
        
        tokens, errores = analizador.analizar(codigo)
        analizador.generar_reporte(tokens, archivo_salida)
        
        print(f"\nAnálisis léxico completado. Resultados guardados en {archivo_salida}")
        
        if errores:
            print("\nSe encontraron los siguientes errores:")
            for error in errores:
                print(error)
    
    except FileNotFoundError:
        print(f"Error: No se pudo encontrar el archivo {archivo_entrada}")
    except Exception as e:
        print(f"Ocurrió un error inesperado: {e}")

if __name__ == "__main__":
    main()